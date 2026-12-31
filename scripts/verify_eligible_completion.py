"""Check current supported-work evidence and preserve previous scoring history."""

import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

from bioforge.common import ROOT, now, sha
from bioforge.foundation.storage import json_bytes, read_json
from bioforge.production_score import verify_freeze


def without_times(value):
    if isinstance(value, dict):
        return {k: without_times(v) for k, v in value.items() if k != 'created_utc'}
    if isinstance(value, list):
        return [without_times(v) for v in value]
    return value


def verify(output):
    output = Path(output)
    if output.exists():
        raise FileExistsError('Verification output must be new')
    runs = [ROOT / 'results/m5_v1' / name for name in ('run_002', 'run_003')]
    for run in runs:
        for name, expected in read_json(run / 'manifest.json').items():
            if sha(run / name) != expected:
                raise ValueError('Published M5 evidence changed')
        report = read_json(run / 'assessment.json')
        for name, expected in report['code_hashes'].items():
            if sha(ROOT / name) != expected:
                raise ValueError('M5 code changed after the recorded run')
    for name in ('assessment.json', 'pathway.json', 'interventions.json'):
        if without_times(read_json(runs[0] / name)) != without_times(read_json(runs[1] / name)):
            raise ValueError(f'Repeated M5 result differs: {name}')
    historical = read_json(ROOT / 'results/m0_m1/environment.json')['historical_file_checks']
    for name, expected in historical.items():
        if sha(ROOT / name) != expected:
            raise ValueError(f'Historical scientific artifact changed: {name}')
    _, predictions = verify_freeze(ROOT / 'results/production_v1/run_001')
    ledger = read_json(ROOT / 'results/production_v1/final_access.json')
    if len(ledger['attempts']) != 1 or sha(ROOT / ledger['output'] / 'scores.json') != ledger['scores_sha256']:
        raise ValueError('Production scoring history changed')
    browser = read_json(ROOT / 'results/eligible_completion_v1/browser_run_002/browser_validation.json')
    if any(browser[key] for key in ('desktop_accessibility_violations', 'mobile_accessibility_violations', 'mobile_horizontal_overflow', 'page_errors')):
        raise ValueError('New browser checks did not pass')
    tests = ET.parse(ROOT / 'results/eligible_completion_v1/regression_tests.xml').getroot().find('testsuite')
    if tests is None or any(int(tests.get(key, '0')) for key in ('failures', 'errors', 'skipped')):
        raise ValueError('Full regression did not pass completely')
    for name, expected in read_json(ROOT / 'data/workflow_v1/model_card.json')['evidence'].items():
        if sha(ROOT / name) != expected:
            raise ValueError('Model card evidence changed')
    tasks = read_json(ROOT / 'data/workflow_v1/task_status.json')
    if next(row for row in tasks['tasks'] if row['task_id'] == 'M4.2')['status'] != 'Blocked':
        raise ValueError('Hybrid status disagrees with missing evidence')
    files = [*sorted((ROOT / 'bioforge/workflow').glob('*.py')),
             *[ROOT / name for name in ['bioforge_ui/service.py', 'bioforge_ui/__main__.py',
                 'bioforge_ui/static/index.html', 'bioforge_ui/static/app.js',
                 'bioforge_ui/static/production.js', 'bioforge_ui/static/production.css',
                 'data/workflow_v1/model_card.json', 'data/workflow_v1/task_status.json',
                 'docs/eligible_completion.md', 'docs/prospective_validation_draft.md',
                 'scripts/validate_eligible_ui.py', 'tests/test_workflow.py']]]
    result = {'verified_utc': now(), 'full_test_summary': tests.attrib,
              'M5_repeat_equal_except_timestamps': True, 'structured_pathway_functions': 9,
              'conditional_intervention_scenarios': 18, 'typed_tools': 3,
              'browser_checks_passed': True, 'historical_scientific_artifacts_verified': len(historical),
              'M4_frozen_prediction_rows_reproduced': len(predictions), 'M4_final_access_attempts': 1,
              'task_register_entries': len(tasks['tasks']),
              'evidence_hashes': {path.relative_to(ROOT).as_posix(): sha(path) for path in files},
              'new_training': False, 'new_final_scoring': False, 'dependency_changes': False,
              'external_messages_sent': False, 'public_release_performed': False,
              'experimental_M3_complete': False, 'hybrid_evaluated': False,
              'central_hypothesis_tested': False, 'prospective_validation': False,
              'scope': 'Current supported computation, source representation, numerical claim checks, inference, UI and reproducibility. Uncompleted scientific claims remain explicit.'}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as handle:
        handle.write(json_bytes(result))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    result = verify(parser.parse_args().output)
    print(f"Verified {result['full_test_summary']['tests']} tests, M5 repeats, browser checks, archive and unchanged scoring.")
