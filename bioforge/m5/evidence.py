"""Versioned evidence cards; curated/model assertions retain their exact scope."""

from bioforge.common import ROOT, sha, digest
from bioforge.foundation.storage import read_json
from bioforge.limonene.evidence import sources, flat_entries, RAW
from bioforge.condition_audit import verify_sources

METADATA = ROOT / 'data/m5_completion_v1'


def verify_inputs():
    for filename in ('source_freeze.json', 'reference_freeze.json'):
        manifest = read_json(METADATA / filename)
        for name, expected in manifest['files'].items():
            path = ROOT / name if filename == 'source_freeze.json' else METADATA / name
            if sha(path) != expected:
                raise ValueError(f'Frozen M5 input changed: {name}; version a deliberate revision')
    sources()
    verify_sources()


def corpus():
    verify_inputs()
    route = read_json(ROOT / 'data/limonene_route_v1/route.json')
    conditions = read_json(ROOT / 'data/m3_conditions_v1/evidence.json')
    definitions = flat_entries(RAW / 'reactions.txt')
    cards = []

    def add(identifier, title, body, facts, locator, primary, scope):
        cards.append({'id': identifier, 'title': title, 'text': body, 'facts': facts,
                      'locator': locator, 'sources': primary, 'semantic_scope': scope,
                      'contains_measured_production_outcomes': False})

    study = {'url': 'https://doi.org/10.1021/acsomega.2c00483.s001',
             'snapshot_sha256': sha(RAW / 'ao2c00483_si_001.pdf'),
             'locator': 'Supplement Note S1, curated function/module mapping'}
    for spec in route['reactions']:
        definition = definitions.get(spec['kegg'])
        if not definition or 'DEFINITION' not in definition:
            raise ValueError('Required primary reaction definition absent')
        facts = [{'subject': spec['id'], 'predicate': 'input_module', 'value': spec['input_module']},
                 {'subject': spec['id'], 'predicate': 'model_reversible', 'value': spec['bounds'][0] < 0 < spec['bounds'][1]},
                 {'subject': spec['id'], 'predicate': 'kegg_reaction', 'value': spec['kegg']}]
        if spec.get('native_overlap'):
            facts.append({'subject': spec['id'], 'predicate': 'native_overlap', 'value': spec['native_overlap']})
        if spec['id'] == 'BF_HMGR':
            facts.append({'subject': spec['id'], 'predicate': 'model_cofactor', 'value': 'NADPH'})
        text = ' '.join([spec['id'], spec['enzyme'], definition['DEFINITION'],
                         f"Input module {spec['input_module']}. Native overlap {spec.get('native_overlap', 'none assigned')}.",
                         'Reversible model bounds.' if spec['bounds'][0] < 0 else 'Forward model bounds.',
                         'Cofactors and coefficients: ' + ', '.join(spec['stoichiometry']),
                         'No calibrated enzyme capacity or experimental thermodynamic assertion.'])
        add('rxn:' + spec['id'], spec['enzyme'], text, facts,
            f"data/limonene_route_v1/route.json:reactions[{spec['id']}]",
            [study, {'url': 'https://www.kegg.jp/entry/' + spec['kegg'],
                     'snapshot_sha256': sha(RAW / 'reactions.txt'), 'locator': spec['kegg'] + '/DEFINITION'}],
            'Reaction chemistry and curated conditional model representation; not measured enzyme activity.')

    model_source = [{'path': 'data/limonene_route_v1/route.json', 'sha256': sha(ROOT / 'data/limonene_route_v1/route.json')}]
    audit_source = [{'path': 'data/m3_conditions_v1/evidence.json', 'sha256': sha(ROOT / 'data/m3_conditions_v1/evidence.json'),
                     'url': 'https://doi.org/10.1021/acsomega.2c00483'}]
    add('model:export', 'Transport and export assumption', route['export']['basis'],
        [{'subject': 'export', 'predicate': 'model_energy_assumption', 'value': 'zero_energy'}],
        'route.json:export.basis', model_source, 'Explicit modelling assumption; no experimentally measured transport cost.')
    add('model:gene_labels', 'Plasmid functional gene labels', route['gene_scope'],
        [{'subject': 'plasmid_genes', 'predicate': 'identifier_scope', 'value': 'functional_labels'}],
        'route.json:gene_scope', model_source, 'Model label semantics, not a genome-sequence assertion.')
    add('limit:thermodynamics', 'Thermodynamic feasibility remains unassessed',
        'Intracellular concentrations and standard energy evidence are unavailable for experimental thermodynamic feasibility. Model direction alone is not proof.',
        [], 'route.json:direction_basis,unresolved', model_source, 'Documented assessment gap, not proof of infeasibility.')
    mapping = [('limit:induction', 'Inducer-response function'), ('limit:uptake', 'Glucose and oxygen uptake'),
               ('limit:biomass', 'Biomass-time exposure'),
               ('limit:assay', 'Extraction recovery, losses and assay response factors'),
               ('assay:dilution', 'Assay dilution'), ('assay:standard', 'Internal-standard basis')]
    for identifier, quantity in mapping:
        finding = next(item for item in conditions['findings'] if item['quantity'] == quantity)
        facts = []
        if identifier == 'assay:dilution':
            geometry = conditions['assay_geometry']
            dilution = (geometry['sample_uL'] + geometry['diluent_uL']) / geometry['sample_uL']
            facts = [{'subject': 'assay', 'predicate': 'nominal_dilution_factor', 'value': dilution}]
        add(identifier, quantity, finding['details'] + ' ' + finding['decision'], facts,
            'evidence.json:findings[' + quantity + ']', audit_source,
            'Reviewed source/audit context. Unidentified quantities do not become numeric measurements.')
    return {'version': 1, 'documents': cards, 'corpus_sha256': digest(cards),
            'source_freeze_sha256': sha(METADATA / 'source_freeze.json'),
            'reference_judgments_used_to_build_index': False}
