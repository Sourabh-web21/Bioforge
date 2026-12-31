"""Run the M3 evidence-resolution assessment with the locked environment."""

import argparse
import json
from pathlib import Path

from .execution import execute

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, required=True)
arguments = parser.parse_args()
report = execute(arguments.output)
print(json.dumps({'completion': report['completion'],
                  'growth_summaries': report['external_growth']['descriptive_summaries']}, indent=2))
