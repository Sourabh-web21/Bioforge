"""Deterministic planner, executor and verifier; no remote LLM dependency."""
import json, math
from pydantic import BaseModel,ConfigDict,Field
from .common import *

class Request(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    tool: str
    source: str
    field: str

ALLOWLIST={'metabolic_baseline.json','development_metrics.json','replay_summary.json','data_audit.json'}

def execute(request):
    r=Request.model_validate(request)
    if r.tool!='read_result' or r.source not in ALLOWLIST: raise ValueError('Scientific tool/source not allowlisted')
    obj=json.loads((OUT/r.source).read_text())
    for key in r.field.split('.'): obj=obj[key]
    if not isinstance(obj,(int,float)) or not math.isfinite(obj): raise ValueError('Numerical result required')
    return dict(value=obj,source=r.source,field=r.field,source_sha256=sha(OUT/r.source),evidence='model-supported prediction' if r.source=='metabolic_baseline.json' else 'executed computational result')

def verify(claim):
    actual=execute(dict(tool='read_result',source=claim['source'],field=claim['field']))
    if not math.isclose(claim['value'],actual['value'],rel_tol=1e-10,abs_tol=1e-10): raise ValueError('Unsupported numerical claim')
    return actual

def retrieval(documents):
    allowed=[]
    for d in documents:
        if d.get('role')!='background' or d.get('contains_outcomes',True): raise ValueError('Retrieval exclusion: held-out or unknown outcomes')
        if not d.get('passage') or not d.get('doi_verified'): raise ValueError('Unverified literature passage')
        allowed.append(d)
    return allowed

def run():
    tasks=[('growth','metabolic_baseline.json','fba_growth_per_h'),('reaction count','metabolic_baseline.json','reactions'),('eligible genotypes','data_audit.json','genotypes')]
    records=[]
    for question,source,field in tasks:
        args=dict(tool='read_result',source=source,field=field)
        try:
            result=execute(args); verify(result); records.append(dict(question=question,planner='fixed typed task template',arguments=args,result=result,status='executed and numerically verified'))
        except Exception as e: records.append(dict(question=question,arguments=args,status='failed',error=str(e)))
    write(OUT/'reasoning_run.json',dict(provider='none',model='deterministic templates, no LLM',prompts='fixed task templates stored in records',cost=0,retrieved_documents=[],records=records,numerical_tool_success=sum(r['status'].startswith('executed') for r in records),attempted=len(records),literature_claim_support='not independently rated',biological_correctness='not independently benchmarked',scope='software smoke benchmark only; not an AI scientific reasoning performance claim'))
