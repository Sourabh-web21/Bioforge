"""Build the M2 foundation and run explicit registry-backed scenarios."""

import argparse
import json
from pathlib import Path

from .identifiers import build_mappings
from .ingestion import build_dataset, load_partition
from .registry import build_registry, get_entry
from .simulation import simulate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('build', help='Verify models, build mappings and prepare the frozen benchmark')
    info = sub.add_parser('model', help='Show a registered reference model and its scope')
    info.add_argument('model_id')
    check = sub.add_parser('partition', help='Show split shape and permitted column names without displaying values')
    check.add_argument('split', choices=['development', 'calibration', 'final_test'])
    check.add_argument('--include-labels', action='store_true')
    scenario = sub.add_parser('simulate', help='Execute a model-supported growth scenario in published model medium')
    scenario.add_argument('--model', required=True, dest='model_id')
    scenario.add_argument('--method', choices=['fba', 'pfba'], default='fba')
    scenario.add_argument('--glucose-cap', type=float)
    scenario.add_argument('--oxygen-cap', type=float)
    scenario.add_argument('--fva', action='store_true', dest='include_fva')
    scenario.add_argument('--fva-fraction', type=float, default=0.9)
    scenario.add_argument('--output', type=Path, help='Optional new path for the scenario JSON result')
    args = parser.parse_args()
    if args.command == 'build':
        registry = build_registry()
        mappings = build_mappings()
        dataset = build_dataset()
        output = {'registered_models': [e['registry_id'] for e in registry['models']],
                  'mapped_reference_models': list(mappings['models']), 'benchmark_id': dataset['benchmark_id'],
                  'splits': dataset['splits'], 'final_test_targets_materialized': dataset['final_test_targets_materialized']}
    elif args.command == 'model':
        output = get_entry(args.model_id)
    elif args.command == 'partition':
        frame = load_partition(args.split, args.include_labels)
        output = {'split': args.split, 'design_groups': len(frame), 'columns': list(frame.columns)}
    else:
        output = simulate({key: value for key, value in vars(args).items() if key not in ('command', 'output')})
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            # A scenario result is an immutable executed record. Refuse to overwrite it.
            with args.output.open('x', encoding='utf-8') as handle:
                json.dump(output, handle, indent=2, allow_nan=False)
                handle.write('\n')
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
