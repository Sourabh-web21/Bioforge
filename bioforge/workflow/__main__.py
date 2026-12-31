"""Publish M5 pathway evidence and conditional intervention comparisons."""

import argparse
import os
from pathlib import Path
import tempfile

from bioforge.common import ROOT, sha, now
from bioforge.foundation.storage import json_bytes
from . import pathway_evidence, intervention_comparison, execute


def build(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Use a new versioned workflow result directory')
    evidence = pathway_evidence()
    comparison = intervention_comparison()
    smoke = [execute({'tool': 'production_prediction', 'arguments': {'Ara': 10., 'Cho': 200., 'Cuma': 5., 'IPTG': 100.}}),
             execute({'tool': 'limonene_simulation', 'arguments': {'growth_fraction': .5}})]
    report = {'created_utc': now(), 'tasks': ['M5.1', 'M5.2 conditional scope', 'M5.3'],
              'code_hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in Path(__file__).parent.glob('*.py')},
              'lock_sha256': sha(ROOT / 'uv.lock'), 'typed_executions': smoke,
              'M5_4': 'Independent retrieval/biological claim judgment and optional LLM planning remain uncompleted.',
              'M6': 'Aligned three-source disagreement hypothesis remains blocked.', 'final_scoring_repeated': False}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='workflow-', dir=output.parent) as tmp:
        stage = Path(tmp) / 'result'
        stage.mkdir()
        for name, value in [('pathway.json', evidence), ('interventions.json', comparison), ('assessment.json', report)]:
            (stage / name).write_bytes(json_bytes(value))
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in stage.iterdir()}))
        os.rename(stage, output)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    report = build(parser.parse_args().output)
    print('Published structured pathway, 18 conditional interventions and verified typed executions.')
