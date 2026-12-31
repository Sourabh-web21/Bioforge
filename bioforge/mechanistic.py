"""Reproducible M3 parent-reference assessment for the limonene benchmark.

Run with ``uv run --locked python -m bioforge.mechanistic --output PATH``.
The output directory must be new. All flux scenarios use the registered medium.
"""

import argparse
import json
import os
from pathlib import Path
import platform
import tempfile

import cobra
from cobra.flux_analysis import find_blocked_reactions, flux_variability_analysis, pfba
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

from bioforge.common import ROOT, now, sha
from bioforge.foundation.registry import load_registered_model
from bioforge.foundation.storage import METADATA, PROTOCOL, read_json
from bioforge.metabolic import consistency


def quality(model):
    """Retain reaction-level findings, including artificial boundary reactions."""
    discrepancies = {}
    unassessable = {}
    for reaction in model.reactions:
        missing = [m.id for m in reaction.metabolites if not m.formula or m.charge is None]
        if missing:
            unassessable[reaction.id] = {'missing_formula_or_charge': missing}
            continue
        try:
            imbalance = reaction.check_mass_balance()
        except (ValueError, TypeError) as error:
            unassessable[reaction.id] = {'error': str(error)}
            continue
        if imbalance:
            discrepancies[reaction.id] = imbalance
    return {'discrepancies_including_boundary_and_biomass': discrepancies,
            'unassessable': unassessable,
            'missing_gene_rule': [r.id for r in model.reactions if not r.gene_reaction_rule],
            'interpretation': 'Model chemistry screen. Boundary and biomass findings require interpretation.'}


def solved(model, solution, growth_id):
    result = {'status': solution.status, 'growth_per_h': None}
    if solution.status == 'optimal':
        result.update(growth_per_h=float(solution.fluxes[growth_id]),
                      numerical_consistency=consistency(model, solution))
    return result


def assess(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Use a new versioned output directory: {output}')
    model, entry = load_registered_model('iML1515')
    original = cobra.io.to_json(model)
    growth_id = entry['objectives']['growth']['reaction_id']
    growth = model.reactions.get_by_id(growth_id)
    glucose = model.reactions.get_by_id(entry['exchange_roles']['glucose'])
    oxygen = model.reactions.get_by_id(entry['exchange_roles']['oxygen'])
    source_paths = [PROTOCOL / name for name in ('protocol.json', 'split_manifest.json', 'row_decisions.json')]
    source_paths += [METADATA / name for name in ('registry.json', 'study_context.json', 'identifier_mappings.json')]
    source_paths += [ROOT / 'uv.lock', Path(__file__), ROOT / 'bioforge/metabolic.py',
                     ROOT / 'bioforge/foundation/registry.py']
    hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in source_paths}
    historical = read_json(ROOT / 'results/m0_m1/environment.json')['historical_file_checks']
    if any(not (ROOT / path).is_file() or sha(ROOT / path) != digest for path, digest in historical.items()):
        raise ValueError('An archived scientific artifact differs from its manifest')
    fba = model.optimize()
    if fba.status != 'optimal' or fba.objective_value <= 0:
        raise ValueError(f'Parent reference is not viable: {fba.status}')
    parsimonious = pfba(model)
    baseline = {'fba': solved(model, fba, growth_id), 'pfba': solved(model, parsimonious, growth_id)}
    flux_ids = [glucose.id, oxygen.id, growth_id, 'ACACT1r', 'IPDDI', 'DMATT']
    ranges = flux_variability_analysis(model, reaction_list=flux_ids, fraction_of_optimum=0.9, processes=1)
    blocked = find_blocked_reactions(model, processes=1)
    chemistry = quality(model)
    sensitivity = []
    for glucose_cap in (0, 1, 5, 10):
        for oxygen_cap in (0, 2, 10, 1000):
            with model:
                glucose.lower_bound = max(glucose.lower_bound, -glucose_cap)
                oxygen.lower_bound = max(oxygen.lower_bound, -oxygen_cap)
                result = solved(model, model.optimize(), growth_id)
                sensitivity.append({'glucose_cap': glucose_cap, 'oxygen_cap': oxygen_cap, **result})
    perturbations = []
    for rid in ('ACACT1r', 'IPDDI', 'DMATT'):
        with model:
            model.reactions.get_by_id(rid).knock_out()
            perturbations.append({'reaction_id': rid, **solved(model, model.optimize(), growth_id)})
    with model:
        for reaction in model.boundary:
            reaction.bounds = (0, 0)
        maintenance = model.reactions.get_by_id('ATPM')
        maintenance.lower_bound = 0
        starvation = solved(model, model.optimize(), growth_id)
        model.objective = maintenance
        energy_solution = model.optimize()
        energy = {'status': energy_solution.status,
                  'maximum_ATPM': float(energy_solution.objective_value) if energy_solution.status == 'optimal' else None,
                  'unit': 'mmol/gDW/h',
                  'maintenance_equation': maintenance.reaction,
                  'scope': 'All boundary fluxes closed, ATP maintenance minimum relaxed to zero. ATP screen only.'}
    if cobra.io.to_json(model) != original:
        raise ValueError('A scenario mutated the parent reference')
    repeated = solved(model, model.optimize(), growth_id)
    if abs(repeated['growth_per_h'] - baseline['fba']['growth_per_h']) > 1e-7:
        raise ValueError('Parent reference optimum changed after scenario isolation')
    numerical = [baseline['fba'], baseline['pfba'], repeated, *sensitivity, *perturbations]
    checks_pass = all(r.get('numerical_consistency', {}).get('passed', False)
                      for r in numerical if r['status'] == 'optimal')
    product_matches = [m.id for m in model.metabolites if 'limonene' in (m.id + ' ' + m.name).lower()]
    pathway = [{'reaction_id': rid, 'name': model.reactions.get_by_id(rid).name,
                'equation': model.reactions.get_by_id(rid).reaction,
                'gpr': model.reactions.get_by_id(rid).gene_reaction_rule,
                'annotation': model.reactions.get_by_id(rid).annotation}
               for rid in ('ACACT1r', 'IPDDI', 'DMATT')]
    report = {
        'schema_version': 1, 'created_utc': now(), 'python': platform.python_version(),
        'model_sha256': entry['sha256'], 'source_hashes': hashes,
        'historical_artifacts_verified': len(historical),
        'model_id': entry['registry_id'], 'solver': 'glpk', 'solver_timeout_seconds': 30,
        'counts': entry['structure']['counts'], 'medium': dict(sorted(model.medium.items())),
        'medium_basis': 'Published parent-model default. Sensitivity caps are hypothetical restrictions in mmol/gDW/h.',
        'baseline': baseline, 'sensitivity': sensitivity, 'perturbations': perturbations,
        'starvation': starvation, 'closed_boundary_ATP_screen': energy,
        'blocked_in_default_medium': blocked,
        'chemistry_summary': {'discrepancies': len(chemistry['discrepancies_including_boundary_and_biomass']),
                              'unassessable': len(chemistry['unassessable'])},
        'native_pathway_references': pathway, 'limonene_metabolite_name_matches': product_matches,
        'registered_production_objective': entry['objectives'].get('limonene'),
        'model_isolation_verified': True, 'optimal_solutions_numerically_consistent': checks_pass,
        'measured_accuracy': 'Unevaluated. Parent strain, induction constraints and assay bridge remain unresolved.',
        'production_envelope': 'Ineligible for limonene until a supported engineered route and production objective exist.',
        'hybrid_eligibility': 'Ineligible. Parent-reference scenarios do not encode the four induction inputs.',
        'final_labels_accessed': False,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='m3-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        for name, value in [('assessment.json', report), ('chemistry.json', chemistry)]:
            (stage / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
        parsimonious.fluxes.to_csv(stage / 'pfba_fluxes.csv', header=['flux_mmol_gDW_h'])
        ranges.to_csv(stage / 'fva_90pct_growth.csv')
        frame = pd.DataFrame(sensitivity)
        figure, axis = plt.subplots(figsize=(7, 4))
        for cap, rows in frame.groupby('oxygen_cap'):
            axis.plot(rows.glucose_cap, rows.growth_per_h, marker='o', label=f'Oxygen cap {cap:g}')
        axis.set(xlabel='Glucose uptake cap (mmol/gDW/h)', ylabel='Maximum growth (1/h)',
                 title='E. coli parent reference — hypothetical uptake restrictions')
        axis.legend(title='mmol/gDW/h', fontsize=8)
        axis.grid(alpha=0.2)
        figure.tight_layout()
        figure.savefig(stage / 'sensitivity.png', dpi=160)
        plt.close(figure)
        (stage / 'manifest.json').write_text(json.dumps({p.name: sha(p) for p in sorted(stage.iterdir())}, indent=2) + '\n', encoding='utf-8')
        os.rename(stage, output)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    result = assess(parser.parse_args().output)
    print(json.dumps({key: result[key] for key in ('baseline', 'chemistry_summary', 'hybrid_eligibility')}, indent=2))
