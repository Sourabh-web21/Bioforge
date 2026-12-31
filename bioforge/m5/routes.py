"""Compare precursor routes at a common absolute biomass-growth requirement."""

import cobra
from cobra.flux_analysis import flux_variability_analysis, pfba

from bioforge.common import ROOT, sha
from bioforge.foundation.storage import read_json
from bioforge.limonene import load_model
from bioforge.limonene.execution import net_reaction
from bioforge.metabolic import consistency


def compare_routes():
    model, parent, provenance = load_model()
    medium = parent['structure']['medium']['uptake_caps']
    actual_caps = {'glucose_default_cap': medium[parent['exchange_roles']['glucose']],
                   'oxygen_default_cap': medium[parent['exchange_roles']['oxygen']]}
    if actual_caps != {'glucose_default_cap': 10, 'oxygen_default_cap': 1000}:
        raise ValueError('Parent medium differs from the frozen M5 comparison protocol')
    model.solver.configuration.tolerances.feasibility = 1e-9
    before = cobra.io.to_json(model)
    biomass = model.reactions.get_by_id(parent['objectives']['growth']['reaction_id'])
    model.objective = biomass
    maximum = model.optimize()
    if maximum.status != 'optimal' or not consistency(model, maximum)['passed']:
        raise ValueError('Cannot establish a numerically valid reference growth requirement')
    floor = float(maximum.fluxes[biomass.id]) * .5
    definitions = [('both_precursor_routes', []), ('MVA_only_DXPRIi_off', ['DXPRIi']),
                   ('native_MEP_only_HMGS_off', ['BF_HMGS']),
                   ('both_entries_off', ['DXPRIi', 'BF_HMGS']), ('LS_off', ['BF_LS'])]
    rows = []
    route = read_json(ROOT / 'data/limonene_route_v1/route.json')
    product = route['export']['exchange_id']
    ids = [item['id'] for item in route['reactions']] + ['DXPRIi', product]
    for label, knockouts in definitions:
        with model:
            for identifier in knockouts:
                model.reactions.get_by_id(identifier).knock_out()
            biomass.lower_bound = floor
            model.objective = model.reactions.get_by_id(product)
            solution = model.optimize()
            row = {'name': label, 'reaction_knockouts': knockouts,
                   'growth_floor_per_h': floor, 'status': solution.status,
                   'limonene_export_mmol_gDW_h': None, 'growth_per_h': None,
                   'consistency': consistency(model, solution), 'FVA': None}
            if solution.status == 'optimal':
                if not row['consistency']['passed']:
                    raise ValueError('Route comparison failed numerical consistency')
                parsimonious = pfba(model)
                if not consistency(model, parsimonious)['passed']:
                    raise ValueError('Route pFBA failed numerical consistency')
                row.update(limonene_export_mmol_gDW_h=float(parsimonious.fluxes[product]),
                           growth_per_h=float(parsimonious.fluxes[biomass.id]),
                           pathway_fluxes={identifier: float(parsimonious.fluxes[identifier]) for identifier in ids},
                           pfba_consistency=consistency(model, parsimonious))
                ranges = flux_variability_analysis(model, reaction_list=ids, fraction_of_optimum=.9, processes=1)
                row['FVA'] = [{'reaction': identifier, 'minimum': float(value.minimum), 'maximum': float(value.maximum)}
                              for identifier, value in ranges.iterrows()]
            rows.append(row)
    with model:
        gene = model.genes.get_by_id('b3708')
        before_gene = {reaction.id: list(reaction.bounds) for reaction in gene.reactions}
        gene.knock_out()
        biomass.lower_bound = floor
        model.objective = model.reactions.get_by_id(product)
        solution = model.optimize()
        gene_case = {'gene': 'b3708', 'name': 'tnaA', 'status': solution.status,
                     'before_bounds': before_gene,
                     'after_bounds': {reaction.id: list(reaction.bounds) for reaction in gene.reactions},
                     'consistency': consistency(model, solution),
                     'limonene_export_mmol_gDW_h': float(solution.fluxes[product]) if solution.status == 'optimal' else None,
                     'scope': 'Reference model GPR intervention; no new measured genotype phenotype.'}
        if solution.status == 'optimal' and not gene_case['consistency']['passed']:
            raise ValueError('Gene intervention failed numerical checks')
    if cobra.io.to_json(model) != before:
        raise ValueError('Route experiments mutated their base model')
    terminals = next(row for row in rows if row['name'] == 'LS_off')
    if terminals['status'] == 'optimal' and abs(terminals['limonene_export_mmol_gDW_h']) > 1e-7:
        raise ValueError('Terminal pathway control failed')
    combined = net_reaction(model, route)
    known_added = {item['id'] for item in route['new_metabolites']}
    attachment = sorted({m.id for spec in route['reactions'] for m in model.reactions.get_by_id(spec['id']).metabolites
                         if m.id not in known_added})
    return {'status': 'executed', 'reference_maximum_growth_per_h': float(maximum.fluxes[biomass.id]),
            'common_growth_floor_per_h': floor, 'route_conditions': rows,
            'gene_case': gene_case,
            'unassessable_gene_case': {'gene': 'glvC/b3683', 'status': 'absent_from_model_GPR_coverage',
                                      'decision': 'No fabricated reaction or quantitative phenotype.'},
            'combined_pathway': combined, 'native_host_attachment_metabolites': attachment,
            'added_reaction_balance': {spec['id']: model.reactions.get_by_id(spec['id']).check_mass_balance() for spec in route['reactions']},
            'provenance': provenance, 'base_model_mutation_check': 'passed',
            'FVA_scope': '90% of each condition maximum export, with the same absolute growth floor. Flux ranges are not statistical uncertainty.',
            'constraints': {**actual_caps, 'unit': 'mmol/gDW/h',
                            'enzyme_bounds': 'Technical bounds, not experimentally calibrated capacities'},
            'enzyme_thermodynamic_evidence': {'reaction_stoichiometry': 'Source-backed and balance checked',
                                             'quantitative_activity': 'unavailable for selected study',
                                             'thermodynamics_under_culture_conditions': 'unassessed',
                                             'transport': route['export']['basis']},
            'independent_intervention_labels': 'Unavailable for the represented construct/conditions; no empirical method-superiority comparison.',
            'historical_parent_quality': {'path': 'results/m3_v1/parent_reference/assessment.json',
                                           'sha256': sha(ROOT / 'results/m3_v1/parent_reference/assessment.json'),
                                           'scope': 'Inherited parent model limitations remain; balance of new route does not clear the parent network.'}}
