"""Train and freeze the preregistered within-study limonene baselines.

Run ``uv run --locked python -m bioforge.production --output PATH``.
Final-test features are predicted after fitting. Final-test labels are inaccessible
through this training entry point and remain reserved for controlled scoring.
"""

import argparse
import math
import os
from pathlib import Path
import platform
import tempfile
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from bioforge.common import ROOT, metrics, now, sha
from bioforge.foundation.ingestion import FEATURES, MANIFEST, TARGET, load_partition
from bioforge.foundation.storage import PROTOCOL, json_bytes, read_json

PLAN = ROOT / 'data/production_models_v1/plan.json'


def conformal_radius(observed, predicted, coverage=0.8):
    observed, predicted = np.asarray(observed, dtype=float), np.asarray(predicted, dtype=float)
    if observed.ndim != 1 or observed.shape != predicted.shape or not len(observed):
        raise ValueError('Require aligned nonempty calibration vectors')
    if not np.isfinite(observed).all() or not np.isfinite(predicted).all() or not 0 < coverage < 1:
        raise ValueError('Require finite calibration values and coverage between zero and one')
    rank = math.ceil((len(observed) + 1) * coverage)
    if rank > len(observed):
        raise ValueError('Calibration set too small for finite requested coverage')
    return float(np.sort(np.abs(observed - predicted))[rank - 1]), rank


def estimator(name, plan):
    if name == 'mean':
        return DummyRegressor(strategy='mean'), {}
    if name == 'ridge':
        return make_pipeline(StandardScaler(), Ridge()), {'ridge__alpha': plan['models']['ridge']['alpha']}
    spec = plan['models']['trees']
    model = ExtraTreesRegressor(n_estimators=spec['n_estimators'], random_state=plan['seed'], n_jobs=1)
    return model, {key: spec[key] for key in ('min_samples_leaf', 'max_features')}


def fit(name, plan, frame):
    model, grid = estimator(name, plan)
    x, y = frame[list(FEATURES)], frame[TARGET]
    if grid:
        search = GridSearchCV(model, grid, scoring='neg_mean_absolute_error',
                              cv=GroupKFold(plan['inner_folds']), n_jobs=1, error_score='raise')
        search.fit(x, y, groups=frame.design_id)
        return search.best_estimator_, search.best_params_
    return model.fit(x, y), {}


def train(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Use a new versioned output directory: {output}')
    start = time.perf_counter()
    plan = read_json(PLAN)
    if plan['features'] != list(FEATURES) or plan['target'] != TARGET:
        raise ValueError('Training plan differs from the frozen feature allowlist')
    paths = [PLAN, MANIFEST, PROTOCOL / 'protocol.json', PROTOCOL / 'split_manifest.json',
             ROOT / 'uv.lock', Path(__file__), ROOT / 'bioforge/foundation/ingestion.py',
             ROOT / 'bioforge/common.py']
    hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}
    development = load_partition('development', include_labels=True)
    calibration = load_partition('calibration', include_labels=True)
    final = load_partition('final_test')
    all_groups = [set(frame.design_id) for frame in (development, calibration, final)]
    if any(all_groups[i] & all_groups[j] for i in range(3) for j in range(i)):
        raise ValueError('Development, calibration and final groups overlap')
    if [len(frame) for frame in (development, calibration, final)] != [57, 12, 12]:
        raise ValueError('Unexpected frozen split sizes')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='production-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        predictions = final[['design_id', *FEATURES]].copy()
        calibration_predictions = calibration[['design_id', TARGET]].copy()
        oof = development[['design_id', TARGET]].copy()
        summaries = {}
        outer = list(GroupKFold(plan['outer_folds']).split(development, groups=development.design_id))
        for name in plan['models']:
            model_start = time.perf_counter()
            oof_values = np.full(len(development), np.nan)
            folds = []
            for index, (train_rows, valid_rows) in enumerate(outer):
                training, validation = development.iloc[train_rows], development.iloc[valid_rows]
                model, parameters = fit(name, plan, training)
                oof_values[valid_rows] = model.predict(validation[list(FEATURES)])
                folds.append({'fold': index, 'train_groups': list(training.design_id),
                              'validation_groups': list(validation.design_id), 'parameters': parameters})
            model, parameters = fit(name, plan, development)
            calibration_values = model.predict(calibration[list(FEATURES)])
            radius, rank = conformal_radius(calibration[TARGET], calibration_values)
            predicted = model.predict(final[list(FEATURES)])
            predictions[name] = predicted
            predictions[name + '_lower'] = predicted - radius
            predictions[name + '_upper'] = predicted + radius
            calibration_predictions[name] = calibration_values
            oof[name] = oof_values
            # The checkpoint also carries the exact feature order, units and scope.
            joblib.dump({'model': model, 'features': list(FEATURES), 'radius': radius,
                         'benchmark_id': plan['benchmark_id'], 'unit': plan['unit'],
                         'plan_sha256': hashes[PLAN.relative_to(ROOT).as_posix()]}, stage / f'{name}.joblib')
            summaries[name] = {'development_nested_oof': metrics(development[TARGET], oof_values),
                               'final_fit_parameters': parameters, 'folds': folds,
                               'conformal_radius_mg_L': radius, 'conformal_rank': rank,
                               'calibration_groups': len(calibration),
                               'training_seconds': time.perf_counter() - model_start}
        selected = min(summaries, key=lambda name: summaries[name]['development_nested_oof']['mae'])
        predictions.to_csv(stage / 'final_predictions.csv', index=False)
        calibration_predictions.to_csv(stage / 'calibration_predictions.csv', index=False)
        oof.to_csv(stage / 'development_oof.csv', index=False)
        report = {'schema_version': 1, 'created_utc': now(), 'python': platform.python_version(),
                  'benchmark_id': plan['benchmark_id'], 'source_hashes': hashes, 'models': summaries,
                  'selected_using_development_only': selected, 'split_groups': [57, 12, 12],
                  'final_labels_accessed': False, 'runtime_seconds': time.perf_counter() - start,
                  'scope': plan['uncertainty_limits'], 'hybrid': plan['hybrid']}
        (stage / 'training.json').write_bytes(json_bytes(report))
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in sorted(stage.iterdir())}))
        if any(sha(ROOT / path) != digest for path, digest in hashes.items()):
            raise ValueError('Training inputs changed during execution')
        os.rename(stage, output)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    result = train(parser.parse_args().output)
    print(result['selected_using_development_only'])
    for name, record in result['models'].items():
        print(name, record['development_nested_oof'])
