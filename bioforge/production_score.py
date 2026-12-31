"""Controlled final scoring after production checkpoints and predictions freeze."""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import tempfile

import joblib
import numpy as np
import openpyxl
import pandas as pd

from bioforge.common import ROOT, metrics, now, sha
from bioforge.foundation.ingestion import FEATURES, load_partition, verify_frozen_groups
from bioforge.foundation.storage import PROTOCOL, checked_source, json_bytes, read_json
from bioforge.production import PLAN

SCORING_PLAN = ROOT / 'data/production_models_v1/scoring_plan.json'


def publish_json(path, value):
    """Publish a complete ledger record even if execution is interrupted."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(json_bytes(value))
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def verify_freeze(run):
    """Verify provenance and reproduce frozen predictions before label access."""
    manifest = read_json(run / 'manifest.json')
    if set(manifest) != {'mean.joblib', 'ridge.joblib', 'trees.joblib', 'training.json',
                         'final_predictions.csv', 'calibration_predictions.csv', 'development_oof.csv'}:
        raise ValueError('Unexpected checkpoint manifest')
    for name, digest in manifest.items():
        if sha(run / name) != digest:
            raise ValueError(f'Frozen model artifact changed: {name}')
    training = read_json(run / 'training.json')
    for path, digest in training['source_hashes'].items():
        if sha(ROOT / path) != digest:
            raise ValueError(f'Training source changed: {path}')
    if training['final_labels_accessed'] or training['benchmark_id'] != read_json(PLAN)['benchmark_id']:
        raise ValueError('Unexpected training provenance')
    frame = load_partition('final_test')
    predictions = pd.read_csv(run / 'final_predictions.csv')
    if predictions[['design_id', *FEATURES]].to_dict('records') != frame.to_dict('records'):
        raise ValueError('Final prediction rows differ from the frozen split')
    for name in ('mean', 'ridge', 'trees'):
        checkpoint = joblib.load(run / f'{name}.joblib')
        if checkpoint['features'] != list(FEATURES) or checkpoint['plan_sha256'] != sha(PLAN):
            raise ValueError('Checkpoint feature or plan mismatch')
        expected = checkpoint['model'].predict(frame[list(FEATURES)])
        if not np.allclose(expected, predictions[name], atol=1e-10, rtol=0):
            raise ValueError('Frozen predictions differ from checkpoint inference')
        for suffix, sign in (('_lower', -1), ('_upper', 1)):
            if not np.allclose(expected + sign * checkpoint['radius'], predictions[name + suffix], atol=1e-10, rtol=0):
                raise ValueError('Frozen uncertainty intervals differ from checkpoint')
    return training, predictions


def score(run, output):
    run, output = Path(run).resolve(), Path(output).resolve()
    training, predictions = verify_freeze(run)
    plan = read_json(SCORING_PLAN)
    identity = {'run_manifest_sha256': sha(run / 'manifest.json'),
                'scoring_plan_sha256': sha(SCORING_PLAN), 'scorer_sha256': sha(Path(__file__))}
    # A single benchmark ledger binds every attempt to the first evaluated freeze.
    ledger = ROOT / 'results/production_v1/final_access.json'
    ledger.parent.mkdir(parents=True, exist_ok=True)
    lock = ledger.with_suffix('.lock')
    descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.close(descriptor)
    try:
        if ledger.exists():
            access = read_json(ledger)
            if access['identity'] != identity or access['output'] != str(output.relative_to(ROOT)):
                raise ValueError('This benchmark was accessed with a different freeze or output path')
            if access['status'] == 'completed':
                if sha(output / 'scores.json') != access['scores_sha256']:
                    raise ValueError('Published scores changed')
                return read_json(output / 'scores.json')
        else:
            if output.exists():
                raise FileExistsError('Scoring output must be new')
            access = {'identity': identity, 'output': str(output.relative_to(ROOT)), 'attempts': [],
                      'public_source_access_history': 'M1/M2 inspected public values for eligibility. M4 training used development/calibration labels only.'}
        access['status'] = 'started'
        access['attempts'].append({'started_utc': now()})
        # Persist intent before reading measured final-test outcomes.
        publish_json(ledger, access)
        # Recover a completed artifact publication if ledger completion was interrupted.
        if output.exists():
            report = read_json(output / 'scores.json')
            if report['identity'] != identity:
                raise ValueError('Existing scores differ from the frozen scoring identity')
            access.update(status='completed', completed_utc=now(), scores_sha256=sha(output / 'scores.json'))
            publish_json(ledger, access)
            return report
        protocol = read_json(PROTOCOL / 'protocol.json')
        groups, row_groups, decisions = verify_frozen_groups(protocol, read_json(PROTOCOL / 'split_manifest.json'),
                                                            read_json(PROTOCOL / 'row_decisions.json'))
        source, checksum = checked_source('data/raw/phase1/' + protocol['source_file'])
        if checksum != protocol['source_sha256']:
            raise ValueError('Workbook differs from frozen protocol')
        values = defaultdict(list)
        workbook = openpyxl.load_workbook(source, read_only=True, data_only=True)
        try:
            rows = iter(workbook[protocol['sheet']].values)
            if tuple(next(rows)[:5]) != (*FEATURES, protocol['target_column']):
                raise ValueError('Unexpected workbook columns')
            for row, observed in enumerate(rows, 2):
                group = row_groups.get(row)
                if group is None or group['split'] != 'final_test':
                    continue
                if tuple(observed[:4]) != tuple(group['features'][f] for f in FEATURES):
                    raise ValueError('Final source features differ from split manifest')
                if decisions[row]['decision'] == 'missing observation, excluded':
                    continue
                value = observed[4]
                if not isinstance(value, (int, float)) or isinstance(value, bool) or not np.isfinite(value) or value < 0:
                    raise ValueError('Invalid final measurement')
                values[group['design_id']].append(value)
        finally:
            workbook.close()
        expected_groups = set(predictions.design_id)
        if set(values) != expected_groups or any(len(v) < 2 for v in values.values()):
            raise ValueError('Final outcomes do not match frozen design groups')
        y = np.array([np.mean(values[group]) for group in predictions.design_id])
        rng = np.random.default_rng(plan['bootstrap']['seed'])
        indices = rng.integers(0, len(y), size=(plan['bootstrap']['resamples'], len(y)))
        scores, bootstraps = {}, {}
        for name in plan['report_models']:
            predicted = predictions[name].to_numpy()
            absolute = np.abs(y - predicted)
            bootstraps[name] = absolute[indices].mean(axis=1)
            scores[name] = {**metrics(y, predicted),
                            'coverage_80pct': float(np.mean((y >= predictions[name + '_lower']) & (y <= predictions[name + '_upper']))),
                            'mean_interval_width_mg_L': float(np.mean(predictions[name + '_upper'] - predictions[name + '_lower'])),
                            'MAE_bootstrap_95pct': np.quantile(bootstraps[name], [0.025, 0.975]).tolist()}
        report = {'created_utc': now(), 'identity': identity, 'scores': scores,
                  'development_selected_model': training['selected_using_development_only'],
                  'paired_MAE_differences_trees_minus_baseline_95pct': {
                      name: np.quantile(bootstraps['trees'] - bootstraps[name], [0.025, 0.975]).tolist()
                      for name in ('mean', 'ridge')},
                  'limitations': plan['limits'], 'unit': protocol['target_units']}
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='score-', dir=output.parent) as temp:
            stage = Path(temp) / 'result'
            stage.mkdir()
            (stage / 'scores.json').write_bytes(json_bytes(report))
            predictions.assign(observed_mean_mg_L=y).to_csv(stage / 'scored_predictions.csv', index=False)
            os.rename(stage, output)
        access.update(status='completed', completed_utc=now(), scores_sha256=sha(output / 'scores.json'))
        publish_json(ledger, access)
        return report
    except Exception as error:
        if ledger.exists():
            access = read_json(ledger)
            if access.get('identity') == identity and access.get('status') != 'completed':
                access.update(status='failed', failure=str(error))
                publish_json(ledger, access)
        raise
    finally:
        lock.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(score(args.run, args.output), indent=2))
