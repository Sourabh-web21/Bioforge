"""Run the M5 source-reference benchmark and common-growth route comparison."""

import argparse
import json
from pathlib import Path

from .assessment import run

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', required=True, type=Path)
args = parser.parse_args()
result = run(args.output)
print(json.dumps({'retrieval': result['retrieval'], 'claim_support': result['claim_support'],
                  'route_conditions': result['route_conditions']}, indent=2))
