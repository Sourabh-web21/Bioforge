"""Evidence-limited Marionette strain derivative, preserving the v1 pathway."""

import zipfile

from pypdf import PdfReader

from bioforge.common import ROOT, sha
from bioforge.condition_audit import verify_sources
from bioforge.foundation.storage import read_json
from bioforge.limonene import load_model


def load_strain_model():
    verify_sources()
    plan = read_json(ROOT / 'data/m3_resolution_v1/plan.json')['strain_curation']
    source = ROOT / plan['source_path']
    table = PdfReader(source).pages[12].extract_text()
    if not all(anchor in table for anchor in ['glvC (replaced)', 'tnaA (disupted)', 'ylbE', 'fliK (V359I)']):
        raise ValueError('Marionette-Wild genotype source anchors changed')
    model, parent, provenance = load_model()
    with zipfile.ZipFile(ROOT / parent['genome_archive']) as archive:
        annotation = archive.read(parent['genome_evidence']['gene_annotation_file']).decode('utf-8')
    mappings = {}
    for symbol in ('glvC', 'tnaA'):
        matches = []
        for line in annotation.splitlines():
            if line.startswith('#'):
                continue
            columns = line.split('\t')
            if len(columns) != 9 or columns[2] != 'gene':
                continue
            attributes = dict(part.split('=', 1) for part in columns[8].split(';') if '=' in part)
            if attributes.get('gene') == symbol:
                matches.append(attributes['locus_tag'])
        if len(matches) != 1:
            raise ValueError(f'Expected unique reference gene mapping for {symbol}')
        mappings[symbol] = matches[0]
    before = {r.id: ({m.id: coefficient for m, coefficient in r.metabolites.items()},
                     r.bounds, r.gene_reaction_rule) for r in model.reactions}
    if mappings['tnaA'] not in model.genes or mappings['glvC'] in model.genes:
        raise ValueError('Unexpected model coverage; review strain curation instead of silently changing it')
    affected = sorted(r.id for r in model.genes.get_by_id(mappings['tnaA']).reactions)
    model.genes.get_by_id(mappings['tnaA']).knock_out()
    changes = [{'reaction': r.id, 'before_bounds': list(before[r.id][1]), 'after_bounds': list(r.bounds)}
               for r in model.reactions if before[r.id][1] != r.bounds]
    if [r['reaction'] for r in changes] != ['TRPAS2']:
        raise ValueError('Unexpected knockout consequences; re-audit GPR logic')
    for r in model.reactions:
        if ({m.id: coefficient for m, coefficient in r.metabolites.items()}, r.gene_reaction_rule) != (before[r.id][0], before[r.id][2]):
            raise ValueError('Strain knockout changed native equations or GPRs')
    model.id = plan['variant_model_id']
    report = {'model_id': model.id, 'source_sha256': sha(source),
              'evidence': plan, 'gene_mappings': mappings,
              'tnaA_GPR_reactions': affected, 'reaction_bound_changes': changes,
              'glvC': 'Replacement source-supported; absent from model GPR coverage, no fabricated reaction edit.',
              'ylbE': 'Source notes correction of likely reference frameshift; no unsupported knockout.',
              'fliK': 'V359I reported, no calibrated metabolic effect assigned.',
              'reference_coordinates': 'Source coordinate values are not transferred to the newer assembly.',
              'scope': 'Conditional reference-genotype derivative. Actual production isolate and regulatory burden remain unverified.',
              'parent_route_provenance': provenance}
    model.notes['strain_curation'] = report['scope']
    return model, parent, report
