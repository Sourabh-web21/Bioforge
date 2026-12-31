"""Build and inspect the versioned limonene stoichiometric model."""

import argparse
import json
from pathlib import Path

from . import simulate
from .evidence import sources
from .execution import execute


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('restore-sources', help='Restore and checksum the pinned source snapshots')
    build = commands.add_parser('build', help='Export the model and executed feasibility assessment')
    build.add_argument('--output', required=True, type=Path)
    scenario = commands.add_parser('simulate', help='Compute a conditional flux scenario')
    scenario.add_argument('--growth-fraction', type=float, default=0.5)
    scenario.add_argument('--glucose-cap', type=float)
    scenario.add_argument('--oxygen-cap', type=float)
    scenario.add_argument('--disable-mep', action='store_true')
    scenario.add_argument('--parsimonious', action='store_true')
    scenario.add_argument('--enzyme-cap', action='append', default=[], metavar='REACTION=FLUX')
    args = parser.parse_args()
    if args.command == 'restore-sources':
        result = {'verified_files': len(sources(restore=True)['files'])}
    elif args.command == 'build':
        result = execute(args.output)
        result = {key: result[key] for key in ('model_id', 'counts', 'net_reaction', 'representative_export_optimum')}
    else:
        request = {key: value for key, value in vars(args).items() if key not in ('command', 'enzyme_cap')}
        caps = {}
        for item in args.enzyme_cap:
            try:
                key, value = item.split('=')
                if key in caps:
                    raise ValueError('duplicate')
                caps[key] = float(value)
            except ValueError:
                parser.error('Use each --enzyme-cap once per reaction, as REACTION=FLUX')
        request['enzyme_caps'] = caps
        result = simulate(request)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
