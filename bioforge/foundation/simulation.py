"""Small, registry-backed scenario interface for the common modelling foundation."""

from typing import Literal

from cobra.flux_analysis import flux_variability_analysis, pfba
from pydantic import Field

from bioforge.metabolic import consistency
from .registry import load_registered_model
from .schema import StrictRecord


class ScenarioInput(StrictRecord):
    model_id: str
    objective: Literal['growth'] = 'growth'
    method: Literal['fba', 'pfba'] = 'fba'
    glucose_cap: float | None = Field(default=None, ge=0)
    oxygen_cap: float | None = Field(default=None, ge=0)
    include_fva: bool = False
    fva_fraction: float = Field(default=0.9, gt=0, le=1)


def simulate(request):
    """Evaluate a growth scenario using the registered model's supplied medium.

    Caps can restrict published uptake bounds. Concentrations or induction levels
    from experiments must not be passed as uptake bounds.
    """
    inputs = ScenarioInput.model_validate(request)
    model, entry = load_registered_model(inputs.model_id)
    objective = entry['objectives'][inputs.objective]
    objective_id = objective['reaction_id']
    original_medium = dict(model.medium)
    applied_bounds = {}
    for role, cap in [('glucose', inputs.glucose_cap), ('oxygen', inputs.oxygen_cap)]:
        reaction_id = entry['exchange_roles'][role]
        reaction = model.reactions.get_by_id(reaction_id)
        original = reaction.bounds
        if cap is not None:
            lower = max(original[0], -cap)
            if lower > original[1]:
                raise ValueError(f'Uptake cap conflicts with the registered {role} reaction bounds')
            reaction.lower_bound = lower
        applied_bounds[role] = {'reaction_id': reaction_id, 'original_bounds': list(original),
                                'applied_bounds': list(reaction.bounds), 'requested_uptake_cap': cap}
    result = {
        'schema_version': 1, 'request': inputs.model_dump(), 'model_sha256': entry['sha256'],
        'organism': entry['organism'], 'applicability': entry['applicability'],
        'medium_basis': 'published model default with optional uptake restrictions',
        'published_uptake_caps': dict(sorted(original_medium.items())),
        'effective_uptake_caps': dict(sorted(model.medium.items())),
        'applied_exchange_bounds': applied_bounds, 'objective_reaction': objective_id,
        'objective_unit': objective['unit'], 'exchange_flux_unit': 'mmol/gDW/h',
        'evidence': 'model-supported computational scenario; measured accuracy is unassessed',
        'limitations': ['No experimental medium conversion, engineered pathway integration or production concentration estimate.',
                        'A mathematically feasible solution does not establish biological performance.'],
    }
    optimum = model.optimize()
    result['status'] = optimum.status
    if optimum.status != 'optimal':
        result['growth'] = None
        return result
    solution = pfba(model) if inputs.method == 'pfba' else optimum
    # pFBA's secondary solver objective is total flux, so read the registered
    # biomass reaction value directly for both methods.
    result['status'] = solution.status
    if solution.status != 'optimal':
        result['growth'] = None
        return result
    result['growth'] = float(solution.fluxes[objective_id])
    result['maximum_growth'] = float(optimum.objective_value)
    result['numerical_consistency'] = consistency(model, solution)
    result['exchange_fluxes'] = {role: float(solution.fluxes[rid]) for role, rid in entry['exchange_roles'].items()}
    if inputs.include_fva:
        ids = list(entry['exchange_roles'].values())
        ranges = flux_variability_analysis(model, reaction_list=ids, fraction_of_optimum=inputs.fva_fraction, processes=1)
        result['exchange_ranges'] = [{'reaction_id': rid, 'minimum': float(ranges.loc[rid, 'minimum']),
                                      'maximum': float(ranges.loc[rid, 'maximum'])} for rid in ids]
    return result
