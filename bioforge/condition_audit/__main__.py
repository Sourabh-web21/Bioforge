"""Audit the M3 condition and measurement evidence without fitting outcomes."""

import argparse
import json
from pathlib import Path

from . import audit, verify_sources


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--restore-sources', action='store_true')
    args = parser.parse_args()
    if args.restore_sources:
        print(json.dumps({'verified_files': len(verify_sources(restore=True)['files'])}))
    if args.output:
        result = audit(args.output)
        print(json.dumps({'closure': result['closure'], 'assay_geometry': result['assay_geometry']}, indent=2))
    elif not args.restore_sources:
        parser.error('Supply --output or --restore-sources')
