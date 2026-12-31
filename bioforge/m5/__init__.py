"""Bounded evidence reasoning and planning over approved scientific tools."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from bioforge.common import ROOT, now, sha
from bioforge.workflow import execute as execute_existing
from .claims import assess
from .retrieval import retrieve
from .routes import compare_routes


class EvidenceToolRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    tool: Literal['retrieve_evidence', 'assess_claim', 'compare_routes',
                  'production_prediction', 'limonene_simulation', 'pathway_evidence']
    arguments: dict = Field(default_factory=dict)


def execute(payload):
    request = EvidenceToolRequest.model_validate(payload)
    if request.tool in ('production_prediction', 'limonene_simulation', 'pathway_evidence'):
        return execute_existing(payload)
    if request.tool == 'retrieve_evidence':
        result = retrieve(request.arguments)
    elif request.tool == 'assess_claim':
        result = assess(request.arguments)
    else:
        if request.arguments:
            raise ValueError('Route comparison uses its frozen protocol and accepts no arguments')
        result = compare_routes()
    return {'tool': request.tool, 'arguments': request.arguments, 'created_utc': now(),
            'result': result, 'claims': [], 'verification_scope': result.get('scope', 'Executed conditional model comparison; empirical validity unassessed.'),
            'implementation_hashes': {path.relative_to(ROOT).as_posix(): sha(path) for path in sorted((ROOT / 'bioforge/m5').glob('*.py'))}}


class PlanRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    task: Literal['find_evidence', 'check_claim', 'compare_routes']
    arguments: dict = Field(default_factory=dict)


def plan_and_execute(payload):
    request = PlanRequest.model_validate(payload)
    tool = {'find_evidence': 'retrieve_evidence', 'check_claim': 'assess_claim', 'compare_routes': 'compare_routes'}[request.task]
    executed = execute({'tool': tool, 'arguments': request.arguments})
    return {'planner': 'Deterministic typed task-to-tool mapping', 'provider': 'none', 'model': 'none',
            'external_inference_cost': 0, 'request': request.model_dump(), 'execution': executed,
            'scope': 'Bounded deterministic orchestration, not open-ended LLM scientific reasoning.'}
