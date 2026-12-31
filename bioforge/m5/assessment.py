"""Publish a frozen-reference retrieval, support and route-comparison assessment."""

import math
import os
from pathlib import Path
import platform
import tempfile
import time

from bioforge.common import ROOT, now, sha
from bioforge.foundation.storage import json_bytes, read_json
from .evidence import METADATA, corpus
from .retrieval import rank
from .claims import assess
from .routes import compare_routes
from . import plan_and_execute


def publish_directory(stage, output):
    """Retry transient Windows directory locks without replacing any output."""
    for attempt in range(6):
        if output.exists():
            raise FileExistsError('Output appeared during execution; refusing replacement')
        try:
            os.rename(stage, output)
            return
        except PermissionError:
            if output.exists() or attempt == 5:
                raise
            time.sleep(.1 * (attempt + 1))


def evaluate_retrieval(documents, queries):
    output = {}
    for method in ('token_overlap', 'BM25'):
        rows = []
        for query in queries:
            found = rank(query['query'], documents, method=method, limit=3)
            returned = [row['id'] for row in found]
            relevant = set(query['relevant'])
            positions = [i + 1 for i, identifier in enumerate(returned) if identifier in relevant]
            discounted = sum(1 / math.log2(position + 1) for position in positions)
            ideal = sum(1 / math.log2(i + 2) for i in range(min(len(relevant), 3)))
            rows.append({'query_id': query['id'], 'query': query['query'], 'expected': query['relevant'],
                         'returned': returned, 'hit_at_1': bool(returned and returned[0] in relevant),
                         'recall_at_3': len(positions) / len(relevant) if relevant else None,
                         'MRR_at_3': 1 / min(positions) if positions else 0,
                         'nDCG_at_3': discounted / ideal if ideal else None,
                         'empty_retrieval': not returned})
        answerable = [row for row in rows if row['expected']]
        unanswered = [row for row in rows if not row['expected']]
        output[method] = {'queries': rows, 'answerable_count': len(answerable), 'no_answer_count': len(unanswered),
                          'hit_at_1': sum(row['hit_at_1'] for row in answerable) / len(answerable),
                          'recall_at_3': sum(row['recall_at_3'] for row in answerable) / len(answerable),
                          'MRR_at_3': sum(row['MRR_at_3'] for row in answerable) / len(answerable),
                          'nDCG_at_3': sum(row['nDCG_at_3'] for row in answerable) / len(answerable),
                          'no_answer_empty_retrieval_rate': sum(row['empty_retrieval'] for row in unanswered) / len(unanswered)}
    return output


def evaluate_claims(examples):
    rows = []
    labels = ('supported', 'contradicted', 'insufficient_evidence')
    confusion = {expected: {observed: 0 for observed in labels} for expected in labels}
    for example in examples:
        result = assess(example['claim'])
        confusion[example['expected']][result['label']] += 1
        rows.append({'id': example['id'], 'expected': example['expected'], 'observed': result['label'],
                     'reference_basis': example['basis'], 'execution': result})
    return {'records': rows, 'confusion_matrix': confusion,
            'accuracy': sum(row['expected'] == row['observed'] for row in rows) / len(rows),
            'unsupported_claim_false_support_count': sum(row['expected'] != 'supported' and row['observed'] == 'supported' for row in rows),
            'scope': 'Fixed source/model-reference statements with typed values and citations; not general prose entailment or independent expert biological accuracy.'}


def run(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Use a new versioned M5 completion directory')
    start = time.perf_counter()
    evidence = corpus()
    references = read_json(METADATA / 'reference_judgments.json')
    retrieval = evaluate_retrieval(evidence['documents'], references['retrieval'])
    claims = evaluate_claims(references['claims'])
    routes = compare_routes()
    plans = [plan_and_execute({'task': 'find_evidence', 'arguments': {'query': 'HMGR NADPH'}}),
             plan_and_execute({'task': 'check_claim', 'arguments': references['claims'][0]['claim']})]
    report = {'version': 1, 'created_utc': now(), 'python': platform.python_version(),
              'elapsed_seconds': time.perf_counter() - start,
              'tasks': ['M5.2', 'M5.4'], 'corpus_documents': len(evidence['documents']),
              'retrieval': {method: {k: v for k, v in result.items() if k != 'queries'} for method, result in retrieval.items()},
              'claim_support': {k: v for k, v in claims.items() if k != 'records'},
              'route_conditions': len(routes['route_conditions']),
              'reference_protocol': read_json(METADATA / 'protocol.json'),
              'reference_freeze': read_json(METADATA / 'reference_freeze.json'),
              'code_hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
              'input_hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(METADATA.glob('*.json'))},
              'lock_sha256': sha(ROOT / 'uv.lock'), 'provider': 'none', 'external_inference_cost': 0,
              'new_final_label_access': False, 'empirical_design_superiority': False,
              'independent_human_ratings': False,
              'scope': 'Executed computational M5 route analysis, deterministic evidence retrieval/planning and source-grounded bounded claim assessment. Missing biological calibration and external expert/prospective validation remain explicit.'}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='m5-completion-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        files = [('corpus.json', evidence), ('retrieval_evaluation.json', retrieval),
                 ('claim_evaluation.json', claims), ('route_comparison.json', routes),
                 ('planner_executions.json', plans), ('assessment.json', report)]
        for name, value in files:
            (stage / name).write_bytes(json_bytes(value))
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in sorted(stage.iterdir())}))
        publish_directory(stage, output)
    return report
