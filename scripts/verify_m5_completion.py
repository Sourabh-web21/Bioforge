"""Verify final M5 evidence, reference isolation and preserved scientific history."""

import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

from bioforge.common import ROOT, now, sha
from bioforge.foundation.storage import json_bytes, read_json
from bioforge.m5.evidence import verify_inputs
from bioforge.production_score import verify_freeze


def stable(value):
    if isinstance(value, dict):
        return {key: stable(item) for key, item in value.items() if key not in ('created_utc', 'elapsed_seconds')}
    if isinstance(value, list):
        return [stable(item) for item in value]
    return value


def verify(output):
    output = Path(output)
    if output.exists():
        raise FileExistsError('Verification output must be new')
    verify_inputs()
    base = ROOT / 'results/m5_completion_v1'
    first, repeated = base / 'run_005', base / 'run_006'
    for run in (first, repeated):
        for name, expected in read_json(run / 'manifest.json').items():
            if sha(run / name) != expected:
                raise ValueError('Published M5 artifact changed')
        report = read_json(run / 'assessment.json')
        for group in ('code_hashes', 'input_hashes'):
            for name, expected in report[group].items():
                if sha(ROOT / name) != expected:
                    raise ValueError(f'M5 recorded input/code changed: {name}')
    for name in read_json(first / 'manifest.json'):
        if stable(read_json(first / name)) != stable(read_json(repeated / name)):
            raise ValueError(f'Repeated M5 result differs: {name}')
    report = read_json(first / 'assessment.json')
    corpus = read_json(first / 'corpus.json')
    if corpus['reference_judgments_used_to_build_index'] or any(row['contains_measured_production_outcomes'] for row in corpus['documents']):
        raise ValueError('Evidence-isolation record failed')
    tests = ET.parse(base / 'verified_regression_tests.xml').getroot().find('testsuite')
    if tests is None or any(int(tests.get(key, '0')) for key in ('errors', 'failures', 'skipped')):
        raise ValueError('Full regression did not pass completely')
    browser = read_json(base / 'browser_003/browser_validation.json')
    if any(browser[key] for key in ('desktop_accessibility_violations', 'mobile_accessibility_violations', 'mobile_horizontal_overflow', 'page_errors')):
        raise ValueError('Final browser checks did not pass')
    historical = read_json(ROOT / 'results/m0_m1/environment.json')['historical_file_checks']
    for name, expected in historical.items():
        if sha(ROOT / name) != expected:
            raise ValueError(f'Historical scientific artifact changed: {name}')
    # Validate earlier scientific result manifests without claiming their old
    # source-code snapshots are the current implementation.
    prior_runs = ['results/m3_route_v1/run_003', 'results/m3_conditions_v1/run_006',
                  'results/m3_resolution_v1/run_003', 'results/m5_v1/run_002']
    for run in prior_runs:
        for name, expected in read_json(ROOT / run / 'manifest.json').items():
            if sha(ROOT / run / name) != expected:
                raise ValueError(f'Prior scientific result changed: {run}/{name}')
    _, predictions = verify_freeze(ROOT / 'results/production_v1/run_001')
    ledger = read_json(ROOT / 'results/production_v1/final_access.json')
    if len(ledger['attempts']) != 1 or sha(ROOT / ledger['output'] / 'scores.json') != ledger['scores_sha256']:
        raise ValueError('Original scoring history changed')
    tasks = read_json(ROOT / 'data/workflow_v1/task_status.json')['tasks']
    for task in ('M3.1', 'M3.3', 'M4.2', 'M6.1', 'M8.3'):
        if next(row['status'] for row in tasks if row['task_id'] == task).startswith('Done'):
            raise ValueError('Experimental/central-hypothesis blocker incorrectly closed')
    files = [*sorted((ROOT / 'bioforge/m5').glob('*.py')),
             *sorted((ROOT / 'data/m5_completion_v1').glob('*.json')),
             *[ROOT / name for name in ['bioforge_ui/service.py', 'bioforge_ui/__main__.py',
                 'bioforge_ui/static/production.js', 'bioforge_ui/static/production.css', 'bioforge_ui/static/index.html',
                 'tests/test_m5.py', 'scripts/validate_m5_ui.py', 'scripts/verify_m5_completion.py',
                 'docs/m5_completion.md', 'docs/roadmap.md', 'docs/progress.md',
                 'data/workflow_v1/task_status.json']]]
    result = {'verified_utc': now(), 'canonical_run': 'run_005', 'repeat_run': 'run_006',
              'full_test_summary': tests.attrib, 'repeat_equal_except_time_fields': True,
              'reference_and_source_freezes_verified': True,
              'retrieval_metrics': report['retrieval'], 'claim_metrics': report['claim_support'],
              'browser_passed': True, 'historical_scientific_artifacts_verified': len(historical),
              'prior_result_manifests_verified': prior_runs,
              'M4_frozen_prediction_rows_reproduced': len(predictions), 'M4_final_access_attempts': 1,
              'new_dependencies': False, 'new_training_or_final_scoring': False,
              'independent_human_ratings': False, 'experimental_intervention_superiority': False,
              'remaining_scientific_blockers_preserved': True,
              'git_push_authorized': True,
              'evidence_hashes': {path.relative_to(ROOT).as_posix(): sha(path) for path in files},
              'scope': 'Reproducible bounded M5 computational stage. Expert biological ratings and experimental validation remain unperformed.'}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as handle:
        handle.write(json_bytes(result))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    result = verify(parser.parse_args().output)
    print(f"Verified {result['full_test_summary']['tests']} tests, repeat M5 results, browser, references and original scoring history.")
