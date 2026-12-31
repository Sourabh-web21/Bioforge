"""Evaluated production inference and evidence-linked conditional pathway tools."""

import math
from typing import Literal

import joblib
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

from bioforge.common import ROOT, sha, now
from bioforge.foundation.ingestion import FEATURES
from bioforge.foundation.storage import read_json
from bioforge.limonene import ProductionScenario, load_model, simulate

RUN = ROOT / 'results/production_v1/run_001'
LEVELS = {'Ara': [2, 10, 50], 'Cho': [50, 200, 500], 'Cuma': [2, 5, 20], 'IPTG': [25, 100, 200]}


class ProductionInput(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)
    Ara: float
    Cho: float
    Cuma: float
    IPTG: float
    model: Literal['trees', 'ridge', 'mean'] = 'trees'


def production_prediction(payload):
    inputs = ProductionInput.model_validate(payload)
    values = inputs.model_dump(exclude={'model'})
    for feature, value in values.items():
        if value not in LEVELS[feature]:
            raise ValueError(f'{feature} must be a studied dose in micromolar: {LEVELS[feature]}')
    ledger = read_json(ROOT / 'results/production_v1/final_access.json')
    if sha(RUN / 'manifest.json') != ledger['identity']['run_manifest_sha256']:
        raise ValueError('Production model manifest differs from the evaluated freeze')
    manifest = read_json(RUN / 'manifest.json')
    for name in ('training.json', f'{inputs.model}.joblib'):
        if sha(RUN / name) != manifest[name]:
            raise ValueError('Frozen production artifact changed')
    training = read_json(RUN / 'training.json')
    for path, expected in training['source_hashes'].items():
        if sha(ROOT / path) != expected:
            raise ValueError('Production training provenance changed')
    checkpoint = joblib.load(RUN / f'{inputs.model}.joblib')
    if checkpoint['features'] != list(FEATURES):
        raise ValueError('Production feature order differs from the checkpoint')
    predicted = float(checkpoint['model'].predict(pd.DataFrame([values], columns=FEATURES))[0])
    radius = float(checkpoint['radius'])
    return {'status': 'predicted', 'model': inputs.model, 'prediction': predicted,
            'lower': predicted - radius, 'upper': predicted + radius,
            'nominal_coverage': .8, 'units': 'mg/L as reported by the source assay',
            'target': '48-hour limonene concentration, profile mean',
            'applicability': 'One MG1655-derived Marionette construct, source culture/assay and studied doses only.',
            'limitations': ['Intervals concern profile means, not individual cultures.',
                           'Shared batches and small calibration/evaluation sets limit generalization.',
                           'Assay reporting basis is retained; no conversion to broth titer.',
                           'No mechanistic or hybrid calibration; no extrapolation to other strains or media.'],
            'checkpoint_sha256': sha(RUN / f'{inputs.model}.joblib'),
            'evaluated_manifest_sha256': sha(RUN / 'manifest.json'),
            'development_selected_model': training['selected_using_development_only'],
            'final_labels_read': False}


def pathway_evidence():
    model, parent, provenance = load_model()
    scenario = simulate({'parsimonious': True}, model=model, parent=parent)
    route = read_json(ROOT / 'data/limonene_route_v1/route.json')
    records = []
    cofactor_ids = {'atp_c', 'adp_c', 'nadph_c', 'nadp_c', 'coa_c', 'pi_c', 'ppi_c'}
    for spec in route['reactions']:
        reaction = model.reactions.get_by_id(spec['id'])
        records.append({'id': reaction.id, 'enzyme': spec['enzyme'], 'equation': reaction.reaction,
                        'gpr': reaction.gene_reaction_rule, 'gene_evidence': route['gene_scope'],
                        'direction': 'reversible' if reaction.reversibility else 'forward model bound',
                        'bounds': list(reaction.bounds), 'input_module': spec['input_module'],
                        'flux_mmol_gDW_h': scenario.get('pathway_fluxes', {}).get(reaction.id),
                        'metabolites': [{'id': m.id, 'name': m.name, 'compartment': m.compartment,
                                         'coefficient': coefficient, 'formula': m.formula, 'charge': m.charge}
                                        for m, coefficient in reaction.metabolites.items()],
                        'cofactors': {m.id: coefficient for m, coefficient in reaction.metabolites.items() if m.id in cofactor_ids},
                        'mass_charge_imbalance': reaction.check_mass_balance(),
                        'native_overlap': spec.get('native_overlap'),
                        'sources': [{'url': 'https://www.kegg.jp/entry/' + spec['kegg'], 'role': 'reaction chemistry'},
                                    {'url': 'https://doi.org/10.1021/acsomega.2c00483.s001', 'role': 'construct function/promoter mapping'}],
                        'thermodynamics': 'not experimentally assessed',
                        'capacity': 'uncalibrated technical bound; inducer dose is not a flux constraint'})
    return {'status': 'available', 'organism': 'E. coli parent-derived limonene model',
            'records': records, 'scenario': scenario, 'provenance': provenance,
            'export_assumption': route['export']['basis'], 'unresolved': route['unresolved'],
            'scope': 'Source-backed representation and executed conditional fluxes; no measured activity or production accuracy claim.'}


def intervention_comparison():
    model, parent, provenance = load_model()
    baseline = simulate({}, model=model, parent=parent)
    rows = []
    for mode in ('native_MEP_retained', 'MVA_only'):
        for reaction in ('BF_HMGS', 'BF_HMGR', 'BF_LS'):
            for cap in (0, .1, 1):
                request = {'disable_mep': mode == 'MVA_only', 'enzyme_caps': {reaction: cap}}
                result = simulate(request, model=model, parent=parent)
                if result['production_status'] == 'optimal' and not result['numerical_consistency']['passed']:
                    raise ValueError('Intervention failed numerical consistency checks')
                rows.append({'mode': mode, 'reaction': reaction, 'hypothetical_cap_mmol_gDW_h': cap,
                             'request': request, 'result': result})
    return {'status': 'executed', 'baseline': baseline, 'candidates': rows, 'provenance': provenance,
            'interpretation': 'Reaction-cap sensitivity, not calibrated gene designs or experimental recommendations. Native MEP bypass can mask upper-MVA restrictions.',
            'evaluation_labels': 'No independent intervention outcome labels available; biological design-method superiority unassessed.'}


class ToolRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    tool: Literal['production_prediction', 'limonene_simulation', 'pathway_evidence']
    arguments: dict = Field(default_factory=dict)


def execute(payload):
    request = ToolRequest.model_validate(payload)
    if request.tool == 'production_prediction':
        result = production_prediction(request.arguments)
        fields = [('prediction', result['units']), ('lower', result['units']), ('upper', result['units'])]
    elif request.tool == 'limonene_simulation':
        scenario = ProductionScenario.model_validate(request.arguments)
        result = simulate(scenario.model_dump())
        result['status'] = result['production_status']
        fields = [('limonene_export', 'mmol/gDW/h'), ('maximum_growth', '1/h')]
        if result['status'] == 'optimal' and not result['numerical_consistency']['passed']:
            raise ValueError('Simulation failed numerical consistency')
    else:
        if request.arguments:
            raise ValueError('Pathway evidence accepts no arguments')
        result = pathway_evidence()
        fields = []
    claims = [{'field': 'result.' + field, 'value': result[field], 'unit': unit}
              for field, unit in fields if result.get(field) is not None]
    record = {'tool': request.tool, 'arguments': request.arguments, 'created_utc': now(),
              'result': result, 'claims': claims,
              'verification_scope': 'Numerical values tied to executed result fields; biological validity and independent claim rating remain separate.'}
    verify_claims(record)
    return record


def verify_claims(record):
    for claim in record['claims']:
        field = claim['field'].split('.')
        if len(field) != 2 or field[0] != 'result':
            raise ValueError('Claim field must reference a direct executed result')
        actual = record['result'][field[1]]
        if record['tool'] == 'production_prediction':
            expected_unit = record['result']['units']
        else:
            expected_unit = {'limonene_export': 'mmol/gDW/h', 'maximum_growth': '1/h'}.get(field[1])
        if claim['unit'] != expected_unit or expected_unit is None:
            raise ValueError('Claim unit differs from the executed quantity')
        if type(actual) not in (int, float) or type(claim['value']) not in (int, float):
            raise ValueError('Finite numeric claim required')
        if not math.isfinite(actual) or not math.isclose(actual, claim['value'], abs_tol=1e-10, rel_tol=1e-10):
            raise ValueError('Numerical claim differs from executed result')
    return True
