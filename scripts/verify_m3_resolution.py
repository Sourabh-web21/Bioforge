"""Verify M3 resolution evidence, repeats and scientific artifact preservation."""

import argparse
import copy
from pathlib import Path
import xml.etree.ElementTree as ET

from bioforge.common import ROOT, now, sha
from bioforge.foundation.storage import json_bytes, read_json
from bioforge.production_score import verify_freeze


def verify(output):
    output = Path(output)
    if output.exists():
        raise FileExistsError('Verification output must be new')
    records = []
    for manifest in ('data/m3_evidence_search_v1/source_manifest.json', 'data/m3_resolution_v1/source_manifest.json'):
        for record in read_json(ROOT / manifest)['files']:
            path = ROOT / record['path']
            if sha(path) != record['sha256'] or path.stat().st_size != record['bytes']:
                raise ValueError(f'Source snapshot changed: {path}')
            records.append(record['path'])
    old_checks = read_json(ROOT / 'results/m0_m1/environment.json')['historical_file_checks']
    for name, expected in old_checks.items():
        if sha(ROOT / name) != expected:
            raise ValueError(f'Historical scientific artifact changed: {name}')
    manifests = ['results/m3_route_v1/run_003', 'results/m3_conditions_v1/run_006',
                 'results/m3_resolution_v1/run_003', 'results/m3_resolution_v1/run_004']
    for folder in manifests:
        for name, expected in read_json(ROOT / folder / 'manifest.json').items():
            if sha(ROOT / folder / name) != expected:
                raise ValueError(f'Published artifact changed: {folder}/{name}')
    canonical = read_json(ROOT / 'results/m3_resolution_v1/run_003/assessment.json')
    repeated = read_json(ROOT / 'results/m3_resolution_v1/run_004/assessment.json')
    for report in (canonical, repeated):
        for name, expected in report['code_hashes'].items():
            if sha(ROOT / name) != expected:
                raise ValueError(f'Assessment source changed: {name}')
        if report['plan_sha256'] != sha(ROOT / 'data/m3_resolution_v1/plan.json'):
            raise ValueError('Assessment plan changed')
        if report['lock_sha256'] != sha(ROOT / 'uv.lock'):
            raise ValueError('Dependency lock changed')
    left, right = copy.deepcopy(canonical), copy.deepcopy(repeated)
    left.pop('created_utc')
    right.pop('created_utc')
    if left != right:
        raise ValueError('Repeated assessment differs beyond timestamp; inspect before claiming reproduction')
    for name in ('external_growth_comparisons.csv', 'external_growth_sensitivity.csv', 'strain_model.json', 'strain_model.xml'):
        if sha(ROOT / 'results/m3_resolution_v1/run_003' / name) != sha(ROOT / 'results/m3_resolution_v1/run_004' / name):
            raise ValueError(f'Repeated file differs: {name}')
    growth = canonical['external_growth']
    if len(growth['sensitivity_scenarios']) != 60 or not all(
            r['status'] == 'optimal' and r['consistency']['passed'] for r in growth['sensitivity_scenarios']):
        raise ValueError('Expected 60 verified optimal sensitivity scenarios')
    if [r['status'] for r in growth['joint_feasibility_diagnostics']] != ['infeasible', 'infeasible']:
        raise ValueError('Recorded negative diagnostic results changed')
    completion = canonical['completion']
    if completion['full_selected_task_M3_complete'] or completion['hybrid_eligible']:
        raise ValueError('Unsupported completion or hybrid claim')
    gaps = read_json(ROOT / 'data/m3_resolution_v1/gaps.json')
    if gaps['full_evidence_closure'] or len(gaps['requirements']) != 4:
        raise ValueError('Completion report and evidence-gap register disagree')
    _, predictions = verify_freeze(ROOT / 'results/production_v1/run_001')
    access = read_json(ROOT / 'results/production_v1/final_access.json')
    if len(access['attempts']) != 1 or sha(ROOT / access['output'] / 'scores.json') != access['scores_sha256']:
        raise ValueError('Original production scoring history changed')
    tests = ET.parse(ROOT / 'results/m3_resolution_v1/verified_regression_tests.xml').getroot().find('testsuite')
    if tests is None or any(int(tests.get(key, '0')) for key in ('errors', 'failures', 'skipped')):
        raise ValueError('Full regression suite did not pass completely')
    result = {'verified_utc': now(), 'canonical_run': 'run_003', 'repeat_run': 'run_004',
              'test_summary': tests.attrib, 'source_snapshots_verified': len(records),
              'historical_scientific_artifacts_verified': len(old_checks),
              'published_manifests_verified': manifests, 'repeat_equal_except_timestamp': True,
              'repeat_growth_tables_and_models_identical': True,
              'optimal_growth_scenarios_verified': 60, 'joint_mean_diagnostics_infeasible': 2,
              'M4_frozen_prediction_rows_reproduced': len(predictions), 'M4_final_access_attempts': len(access['attempts']),
              'new_final_scoring': False, 'new_dependencies': False, 'external_messages_sent': False,
              'full_M3_experimental_completion': False, 'hybrid_eligible': False,
              'scope': 'Source integrity, numerical consistency, repeatability, physical arithmetic and regression correctness. Original-cohort measured mechanistic accuracy remains unavailable.',
              'evidence_hashes': {name: sha(ROOT / name) for name in [
                  'data/m3_resolution_v1/plan.json', 'data/m3_resolution_v1/gaps.json',
                  'data/m3_resolution_v1/source_manifest.json', 'data/m3_resolution_v1/acquisition_log.json',
                  'docs/m3_resolution.md', 'docs/m3_data_requests.md',
                  'tests/test_m3_validation.py', 'scripts/verify_m3_resolution.py']},
              'commands': ['uv sync --locked --all-groups',
                           'uv run --locked python -m bioforge.m3_validation --output results/m3_resolution_v1/run_003',
                           'uv run --locked python -m bioforge.m3_validation --output results/m3_resolution_v1/run_004',
                           'uv run --locked python -m pytest -q --junitxml=results/m3_resolution_v1/verified_regression_tests.xml',
                           'uv run --locked python -m scripts.verify_m3_resolution --output results/m3_resolution_v1/verification.json']}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as handle:
        handle.write(json_bytes(result))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    result = verify(parser.parse_args().output)
    print(f"Verified {result['test_summary']['tests']} tests, {result['source_snapshots_verified']} sources and 60 scenarios; full experimental M3 remains blocked.")
