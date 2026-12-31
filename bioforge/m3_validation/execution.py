"""Execute external growth checks and the evidence-limited strain derivative."""

import os
from pathlib import Path
import platform
import re
import tempfile

import cobra
from cobra.flux_analysis import flux_variability_analysis, pfba
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pypdf import PdfReader

from bioforge.common import ROOT, now, sha
from bioforge.foundation.registry import load_registered_model
from bioforge.foundation.storage import json_bytes, read_json
from bioforge.limonene import simulate
from bioforge.metabolic import consistency
from . import assay_concentrations, integrate_product_mass
from .strain import load_strain_model

PLAN = ROOT / 'data/m3_resolution_v1/plan.json'


def verify_growth_observations(plan):
    source = ROOT / plan['source_path']
    if sha(source) != plan['source_sha256']:
        raise ValueError('Published growth source differs from the planned snapshot')
    table = PdfReader(source).pages[4].extract_text()
    if 'TABLE 3' not in table:
        raise ValueError('Expected primary growth table on PDF page 5')
    for item in plan['observations']:
        pattern = (rf"{item['temperature_C']}\s*°C PcL,MM\s+"
                   rf"{item['growth_per_h']:.2f} ± {item['growth_plus_minus']:.2f}\s+"
                   rf"{item['glucose_mmol_gDW_h']:.2f} ± {item['glucose_plus_minus']:.2f}")
        match = re.search(pattern, table)
        if match is None:
            raise ValueError('Planned observation does not match its primary table row')
        line = table[match.start():].splitlines()[0]
        acetate = f"{item['acetate_mol_mol_glucose']:.2f} ± {item['acetate_plus_minus']:.2f}"
        if acetate not in line:
            raise ValueError('Acetate yield does not match primary table row')
    return source


def growth_assessment(model, entry, plan):
    """Restore solver settings even if an assessment fails part-way through."""
    previous_feasibility = model.solver.configuration.tolerances.feasibility
    try:
        model.solver.configuration.tolerances.feasibility = 1e-9
        return _growth_assessment(model, entry, plan)
    finally:
        model.solver.configuration.tolerances.feasibility = previous_feasibility


def _growth_assessment(model, entry, plan):
    """Compare fixed, unfit scenarios; keep target-conditioned diagnostics apart."""
    before = cobra.io.to_json(model)
    biomass_id = entry['objectives']['growth']['reaction_id']
    settings = plan['fixed_before_new_solves']
    central, sensitivities, feasibility = [], [], []
    for observation in plan['observations']:
        for variant in settings['acetate_variants']:
            for offset in (-1, 0, 1):
                uptake = observation['glucose_mmol_gDW_h'] + offset * observation['glucose_plus_minus']
                for oxygen in settings['oxygen_caps_mmol_gDW_h']:
                    with model:
                        model.objective = model.reactions.get_by_id(biomass_id)
                        model.reactions.get_by_id(entry['exchange_roles']['glucose']).bounds = (-uptake, -uptake)
                        model.reactions.get_by_id(entry['exchange_roles']['oxygen']).lower_bound = -oxygen
                        if variant != 'unconstrained':
                            acetate = uptake * observation['acetate_mol_mol_glucose']
                            model.reactions.get_by_id('EX_ac_e').bounds = (acetate, acetate)
                        solution = model.optimize()
                        row = {'condition': observation['id'], 'temperature_C': observation['temperature_C'],
                               'acetate_variant': variant, 'glucose_offset_reported_plus_minus': offset,
                               'fixed_glucose_uptake_mmol_gDW_h': uptake, 'oxygen_cap_mmol_gDW_h': oxygen,
                               'status': solution.status, 'maximum_growth_per_h': None,
                               'measured_growth_per_h': observation['growth_per_h'],
                               'signed_deviation_per_h': None, 'absolute_deviation_per_h': None,
                               'consistency': consistency(model, solution)}
                        if solution.status == 'optimal':
                            predicted = float(solution.fluxes[biomass_id])
                            deviation = predicted - observation['growth_per_h']
                            row.update(maximum_growth_per_h=predicted, signed_deviation_per_h=deviation,
                                       absolute_deviation_per_h=abs(deviation),
                                       actual_oxygen_uptake_mmol_gDW_h=-float(solution.fluxes['EX_o2_e']))
                            if not row['consistency']['passed']:
                                raise ValueError(f'External growth solution failed consistency checks: {row}')
                        sensitivities.append(row)
                        if offset == 0 and oxygen == settings['central_oxygen_cap']:
                            if solution.status == 'optimal':
                                parsimonious = pfba(model)
                                row = dict(row, pfba_consistency=consistency(model, parsimonious),
                                           pfba_growth_per_h=float(parsimonious.fluxes[biomass_id]))
                                if not row['pfba_consistency']['passed']:
                                    raise ValueError('External pFBA solution failed consistency checks')
                            central.append(row)
        with model:
            # The observed growth rate is a diagnostic input here, never a
            # fitted parameter or target used to select prediction scenarios.
            uptake = observation['glucose_mmol_gDW_h']
            model.reactions.get_by_id('EX_glc__D_e').bounds = (-uptake, -uptake)
            acetate = uptake * observation['acetate_mol_mol_glucose']
            model.reactions.get_by_id('EX_ac_e').bounds = (acetate, acetate)
            model.reactions.get_by_id(biomass_id).bounds = (observation['growth_per_h'], observation['growth_per_h'])
            solution = model.optimize()
            diagnostic = {'condition': observation['id'], 'status': solution.status,
                          'scope': 'Joint feasibility with measured growth as a fixed input; not prediction accuracy.',
                          'consistency': consistency(model, solution)}
            if solution.status == 'optimal':
                if not diagnostic['consistency']['passed']:
                    raise ValueError('Joint feasibility solution failed numerical checks')
                ranges = flux_variability_analysis(model, reaction_list=['EX_o2_e'], fraction_of_optimum=0, processes=1)
                diagnostic['compatible_oxygen_uptake_range_mmol_gDW_h'] = [
                    -float(ranges.loc['EX_o2_e', 'maximum']), -float(ranges.loc['EX_o2_e', 'minimum'])]
            feasibility.append(diagnostic)
    if cobra.io.to_json(model) != before:
        raise ValueError('External assessment mutated the registered parent model')
    summaries = []
    for variant in settings['acetate_variants']:
        rows = [r for r in central if r['acetate_variant'] == variant]
        complete = all(r['status'] == 'optimal' for r in rows) and len(rows) == len(plan['observations'])
        summaries.append({'variant': variant, 'conditions': len(rows),
                          'mean_absolute_deviation_per_h': sum(r['absolute_deviation_per_h'] for r in rows) / len(rows) if complete else None,
                          'interpretation': 'Descriptive comparison of two published condition means; no independent accuracy or uncertainty claim.'})
    return {'central_comparisons': central, 'descriptive_summaries': summaries,
            'sensitivity_scenarios': sensitivities, 'joint_feasibility_diagnostics': feasibility,
            'model_sha256': entry['sha256'], 'baseline_medium': entry['structure']['medium'],
            'plan': plan, 'model_mutation_check': 'passed', 'fitted_parameters': False,
            'calibrates_Marionette_production': False}


def execute(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Use a new versioned M3 assessment directory')
    plan = read_json(PLAN)
    verify_growth_observations(plan['external_growth_assessment'])
    parent_model, parent_entry = load_registered_model('iML1515')
    growth = growth_assessment(parent_model, parent_entry, plan['external_growth_assessment'])
    strain, entry, curation = load_strain_model()
    strain_before = cobra.io.to_json(strain)
    scenarios = {'reference': simulate({'parsimonious': True}, model=strain, parent=entry),
                 'MVA_only': simulate({'disable_mep': True}, model=strain, parent=entry),
                 'LS_off': simulate({'enzyme_caps': {'BF_LS': 0}}, model=strain, parent=entry)}
    for name, result in scenarios.items():
        if result['production_status'] != 'optimal' or not result['numerical_consistency']['passed']:
            raise ValueError(f'Strain scenario failed: {name}')
    if abs(scenarios['LS_off']['limonene_export']) > 1e-7:
        raise ValueError('Strain derivative failed terminal pathway control')
    if cobra.io.to_json(strain) != strain_before:
        raise ValueError('Scenario mutation escaped the strain derivative')
    formed = integrate_product_mass([0, 2], [1, 3], [2, 4], [0.01, 0.01], molecular_weight_mg_mmol=136.24)
    example = {'kind': 'synthetic dimensional example, not experimental evidence',
               'time_h': [0, 2], 'formation_mmol_gDW_h': [1, 3], 'biomass_gDW_L': [2, 4],
               'culture_volume_L': [0.01, 0.01], 'molecular_weight_mg_mmol': 136.24,
               'formed_product_mg': formed,
               'assay_inputs': {'new_product_recovery_fraction': 0.8, 'initial_product_mg': 0.2,
                                'initial_product_retained_fraction': 0.5, 'overlay_volume_L': 0.002,
                                'dilution_factor': 10, 'culture_reference_volume_L': 0.01,
                                'reporting_basis': 'vial'}}
    example['result'] = assay_concentrations(formed_product_mg=formed, **example['assay_inputs'])
    closure = {'computational_baseline': 'verified',
               'measurement_calculation_implementation': 'verified with analytical examples; empirical inputs missing',
               'external_growth_comparison': 'executed exploratory conditional comparison',
               'condition_matched_strain_and_constraints': False,
               'design_specific_activity_mapping': False,
               'identified_measurement_bridge': False,
               'measured_mechanistic_accuracy': False,
               'full_selected_task_M3_complete': False,
               'hybrid_eligible': False,
               'reason': 'Original-cohort uptake/activity/biomass and assay reporting/recovery remain unavailable; external checks do not fill these inputs.'}
    report = {'version': 1, 'created_utc': now(), 'python': platform.python_version(),
              'plan_sha256': sha(PLAN), 'lock_sha256': sha(ROOT / 'uv.lock'),
              'code_hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
              'external_growth': growth, 'strain_curation': curation, 'strain_scenarios': scenarios,
              'measurement_example': example, 'completion': closure,
              'production_labels_used': False, 'new_final_scoring': False, 'external_messages_sent': False}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='m3-resolution-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        (stage / 'assessment.json').write_bytes(json_bytes(report))
        (stage / 'plan.json').write_bytes(PLAN.read_bytes())
        (stage / 'completion.json').write_bytes(json_bytes(closure))
        (stage / 'measurement_example.json').write_bytes(json_bytes(example))
        pd.DataFrame(growth['central_comparisons']).to_csv(stage / 'external_growth_comparisons.csv', index=False)
        pd.DataFrame(growth['sensitivity_scenarios']).to_csv(stage / 'external_growth_sensitivity.csv', index=False)
        cobra.io.save_json_model(strain, str(stage / 'strain_model.json'))
        cobra.io.write_sbml_model(strain, str(stage / 'strain_model.xml'))
        for model_file, loader in [('strain_model.json', cobra.io.load_json_model), ('strain_model.xml', cobra.io.read_sbml_model)]:
            restored = loader(str(stage / model_file))
            if restored.reactions.TRPAS2.bounds != (0, 0):
                raise ValueError('Strain curation lost during model export')
            restored.solver = 'glpk'
            repeated = simulate({}, model=restored, parent=entry)
            if repeated['production_status'] != 'optimal' or abs(repeated['limonene_export'] - scenarios['reference']['limonene_export']) > 1e-6:
                raise ValueError('Strain model round-trip changed the reference optimum')
        rows = growth['central_comparisons']
        figure, axis = plt.subplots(figsize=(7, 4))
        for variant in plan['external_growth_assessment']['fixed_before_new_solves']['acetate_variants']:
            selected = [r for r in rows if r['acetate_variant'] == variant and r['status'] == 'optimal']
            label = 'Glucose input' if variant == 'unconstrained' else 'Glucose + acetate inputs'
            axis.scatter([r['measured_growth_per_h'] for r in selected], [r['maximum_growth_per_h'] for r in selected], label=label)
        axis.plot([0, 0.8], [0, 0.8], '--', color='grey')
        axis.set(xlabel='Reported MG1655 growth (1/h)', ylabel='Conditional maximum growth (1/h)',
                 title='Exploratory parent-model comparison; two published conditions')
        axis.legend()
        figure.tight_layout()
        figure.savefig(stage / 'external_growth_comparison.png', dpi=160)
        plt.close(figure)
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in sorted(stage.iterdir())}))
        os.rename(stage, output)
    return report
