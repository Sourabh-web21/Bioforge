"""Execute and publish a versioned pathway-model feasibility assessment."""

import json
import os
from pathlib import Path
import platform
import tempfile

import cobra
from cobra.flux_analysis import flux_variability_analysis, pfba
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

from bioforge.common import ROOT, digest, now, sha
from bioforge.foundation.storage import json_bytes, read_json
from bioforge.metabolic import consistency
from . import load_model, simulate
from .evidence import METADATA


def net_reaction(model, route):
    # Two C5 precursors consume six acetyl-CoA through the mevalonate route.
    weights = {'BF_ATOB': 2, 'BF_HMGS': 2, 'BF_HMGR': 2, 'BF_MK': 2,
               'BF_PMK': 2, 'BF_PMD': 2, 'BF_IDI': 1, 'BF_GPPS': 1, 'BF_LS': 1}
    net = cobra.Reaction('pathway_net')
    for rid, scale in weights.items():
        net.add_metabolites({m: scale * value for m, value in model.reactions.get_by_id(rid).metabolites.items()})
    if net.check_mass_balance():
        raise ValueError('Combined mevalonate-to-limonene route is imbalanced')
    if any(m.id.startswith('bf_') and m.id != 'bf_lims_c' for m in net.metabolites):
        raise ValueError('An intermediate did not cancel in the complete route')
    return {'reaction': net.reaction, 'stoichiometry': {m.id: v for m, v in net.metabolites.items()},
            'mass_and_charge_balance': net.check_mass_balance(), 'pathway_weights': weights}


def execute(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Output must be a new versioned directory: {output}')
    model, parent, provenance = load_model()
    route = read_json(METADATA / 'route.json')
    before = cobra.io.to_json(model)
    envelope = [simulate({'growth_fraction': fraction, 'parsimonious': True}, model=model, parent=parent)
                for fraction in (0, 0.25, 0.5, 0.75, 0.9, 1)]
    scenarios = {}
    for name, request in {
        'MVA_only': {'disable_mep': True},
        'MVA_off_native_MEP_retained': {'enzyme_caps': {'BF_HMGS': 0}},
        'both_precursor_entries_off': {'disable_mep': True, 'enzyme_caps': {'BF_HMGS': 0}},
        'limonene_synthase_off': {'enzyme_caps': {'BF_LS': 0}},
    }.items():
        scenarios[name] = simulate(request, model=model, parent=parent)
    with model:
        model.reactions.get_by_id('BF_LIMt').knock_out()
        scenarios['export_transport_off'] = simulate({}, model=model, parent=parent)
    sensitivities = [simulate({'glucose_cap': glucose, 'oxygen_cap': oxygen}, model=model, parent=parent)
                     for glucose in (1, 5, 10) for oxygen in (0, 2, 10, 1000)]
    capacities = [simulate({'disable_mep': True, 'enzyme_caps': {'BF_HMGS': cap}}, model=model, parent=parent)
                  for cap in (0, 0.01, 0.1, 1, 10, 1000)]
    with model:
        for reaction in model.boundary:
            reaction.bounds = (0, 0)
        model.reactions.get_by_id('ATPM').lower_bound = 0
        # Reopen only secretion so carbon-free production is tested directly.
        product = model.reactions.get_by_id(route['export']['exchange_id'])
        product.upper_bound = route['technical_upper_bound']
        model.objective = product
        solution = model.optimize()
        starvation = {'status': solution.status,
                      'limonene_export': float(solution.objective_value) if solution.status == 'optimal' else None,
                      'consistency': consistency(model, solution),
                      'setup': 'Every boundary closed except limonene secretion, maintenance minimum zero.'}
        product.upper_bound = 0
        model.objective = model.reactions.get_by_id('ATPM')
        solution = model.optimize()
        energy = {'status': solution.status,
                  'ATP_maintenance_maximum': float(solution.objective_value) if solution.status == 'optimal' else None,
                  'consistency': consistency(model, solution),
                  'setup': 'All boundary fluxes closed, maintenance minimum zero. Selected ATP screen.'}
    with model:
        biomass = model.reactions.get_by_id(parent['objectives']['growth']['reaction_id'])
        model.objective = biomass
        maximum = model.optimize()
        biomass.lower_bound = max(0, float(maximum.objective_value)) * 0.5
        model.objective = model.reactions.get_by_id(route['export']['exchange_id'])
        optimum = model.optimize()
        flux = pfba(model)
        ids = [s['id'] for s in route['reactions']] + [route['export']['exchange_id']]
        ranges = flux_variability_analysis(model, reaction_list=ids, fraction_of_optimum=0.9, processes=1)
        flux_check = consistency(model, flux)
    if cobra.io.to_json(model) != before:
        raise ValueError('A simulation changed the base model')
    checks = []
    for item in [*envelope, *scenarios.values(), *sensitivities, *capacities]:
        for key in ('growth_consistency', 'numerical_consistency'):
            if key in item:
                checks.append(item[key]['passed'])
    if not checks or not all(checks) or not flux_check['passed']:
        raise ValueError('An optimal solution failed numerical consistency')
    for control in (scenarios['limonene_synthase_off'], scenarios['export_transport_off']):
        if control['production_status'] != 'optimal' or abs(control['limonene_export']) > 1e-7:
            raise ValueError('A required terminal-route knockout failed to stop export')
    if starvation['status'] != 'optimal' or abs(starvation['limonene_export']) > 1e-7:
        raise ValueError('Carbon-free product screen failed')
    if energy['status'] != 'optimal' or abs(energy['ATP_maintenance_maximum']) > 1e-7:
        raise ValueError('Closed-boundary ATP screen failed')
    model.objective = model.reactions.get_by_id(route['export']['exchange_id'])
    report = {'version': 1, 'created_utc': now(), 'python': platform.python_version(),
              'model_id': model.id, 'model_semantic_sha256': digest(json.loads(cobra.io.to_json(model))),
              'provenance': provenance, 'net_reaction': net_reaction(model, route),
              'counts': {'reactions': len(model.reactions), 'metabolites': len(model.metabolites), 'genes': len(model.genes)},
              'source_code_hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
              'lock_sha256': sha(ROOT / 'uv.lock'), 'parent_medium': dict(sorted(model.medium.items())),
              'envelope': envelope, 'controls': scenarios, 'uptake_sensitivity': sensitivities,
              'HMGS_flux_cap_sensitivity_MVA_only': capacities, 'carbon_free_control': starvation,
              'closed_boundary_ATP_control': energy, 'numerical_checks_passed': True,
              'representative_pfba_consistency': flux_check,
              'FVA_basis': '90% of maximal export, with at least 50% of scenario-specific maximal growth.',
              'representative_export_optimum': float(optimum.objective_value),
              'export_assumption': route['export']['basis'], 'flux_unit': route['flux_unit'],
              'experimental_accuracy': 'Unassessed. No fitted concentration predictor, experimental uptake, induction calibration or assay bridge introduced.',
              'historical_production_scoring': 'Existing M4 frozen models and final-access history retained. No concentration labels used.'}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='limonene-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        cobra.io.save_json_model(model, str(stage / 'model.json'))
        cobra.io.write_sbml_model(model, str(stage / 'model.xml'))
        ranges.to_csv(stage / 'pathway_fva.csv')
        flux.fluxes.to_csv(stage / 'representative_pfba_fluxes.csv', header=['mmol_gDW_h'])
        (stage / 'assessment.json').write_bytes(json_bytes(report))
        table = pd.DataFrame([{'growth_fraction': r['request']['growth_fraction'],
                               'minimum_growth_per_h': r['required_growth'],
                               'maximum_export_mmol_gDW_h': r['limonene_export'],
                               'status': r['production_status']} for r in envelope])
        table.to_csv(stage / 'production_envelope.csv', index=False)
        figure, axis = plt.subplots(figsize=(7, 4))
        axis.plot(table.minimum_growth_per_h, table.maximum_export_mmol_gDW_h, marker='o')
        axis.set(xlabel='Required growth (1/h)', ylabel='Maximum limonene export (mmol/gDW/h)',
                 title='Conditional pathway model - parent-reference medium')
        axis.grid(alpha=0.25)
        figure.tight_layout()
        figure.savefig(stage / 'production_envelope.png', dpi=160)
        plt.close(figure)
        # The exported production objective is explicit. Round-trip both formats.
        for restored in (cobra.io.load_json_model(str(stage / 'model.json')),
                         cobra.io.read_sbml_model(str(stage / 'model.xml'))):
            restored.solver = 'glpk'
            result = restored.optimize()
            if result.status != 'optimal' or abs(result.objective_value - envelope[0]['limonene_export']) > 1e-6:
                raise ValueError('Exported model round-trip changed the production optimum')
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in sorted(stage.iterdir())}))
        os.rename(stage, output)
    return report
