"""Source-backed stoichiometric limonene extension and explicit flux scenarios."""

import cobra
from cobra.flux_analysis import pfba
from pydantic import BaseModel, ConfigDict, Field, field_validator

from bioforge.common import sha
from bioforge.foundation.registry import load_registered_model
from bioforge.foundation.storage import read_json
from bioforge.metabolic import consistency
from .evidence import METADATA, sources, validate_chemistry


class ProductionScenario(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    growth_fraction: float = Field(default=0.5, ge=0, le=1)
    glucose_cap: float | None = Field(default=None, ge=0)
    oxygen_cap: float | None = Field(default=None, ge=0)
    enzyme_caps: dict[str, float] = Field(default_factory=dict)
    disable_mep: bool = False
    parsimonious: bool = False

    @field_validator('enzyme_caps')
    @classmethod
    def valid_caps(cls, caps):
        import math
        if any(not math.isfinite(value) or value < 0 for value in caps.values()):
            raise ValueError('Enzyme flux caps must be finite and nonnegative')
        return caps


def load_model():
    """Return a fresh extension, retaining every native parent reaction."""
    sources()
    route = read_json(METADATA / 'route.json')
    model, parent = load_registered_model(route['parent_registry_id'])
    parent_counts = (len(model.reactions), len(model.metabolites), len(model.genes))
    for spec in route['new_metabolites']:
        if spec['id'] in model.metabolites:
            raise ValueError(f'Route metabolite collides with parent: {spec["id"]}')
        metabolite = cobra.Metabolite(spec['id'], name=spec['name'], formula=spec['formula'],
                                     charge=spec['charge'], compartment=spec['compartment'])
        metabolite.annotation = {'kegg.compound': spec['kegg']}
        model.add_metabolites([metabolite])
    for spec in route['reactions']:
        if spec['id'] in model.reactions:
            raise ValueError(f'Route reaction collides with parent: {spec["id"]}')
        reaction = cobra.Reaction(spec['id'], name=spec['enzyme'],
                                  lower_bound=spec['bounds'][0], upper_bound=spec['bounds'][1])
        reaction.add_metabolites({model.metabolites.get_by_id(key): value for key, value in spec['stoichiometry'].items()})
        reaction.gene_reaction_rule = 'plasmid_' + spec['source_heading']
        reaction.annotation = {'kegg.reaction': spec['kegg'], 'ec-code': spec['ec']}
        reaction.notes = {'source': 'doi:10.1021/acsomega.2c00483; Supplement Note S1',
                          'planned_input_module': spec['input_module'],
                          'capacity_basis': 'Technical bound only. Induction-dependent capacity uncalibrated.'}
        model.add_reactions([reaction])
    export = route['export']
    transport = cobra.Reaction(export['transport_id'], lower_bound=0,
                                upper_bound=route['technical_upper_bound'])
    transport.add_metabolites({model.metabolites.get_by_id('bf_lims_c'): -1,
                               model.metabolites.get_by_id('bf_lims_e'): 1})
    transport.notes = {'assumption': export['basis']}
    model.add_reactions([transport])
    model.add_boundary(model.metabolites.get_by_id('bf_lims_e'), type='exchange',
                       reaction_id=export['exchange_id'], lb=0, ub=route['technical_upper_bound'])
    model.id = route['model_id']
    sequence = validate_chemistry(model, route)
    if transport.check_mass_balance():
        raise ValueError('Limonene transport is imbalanced')
    provenance = {'parent_sha256': parent['sha256'], 'parent_counts': parent_counts,
                  'route_sha256': sha(METADATA / 'route.json'),
                  'sources_sha256': sha(METADATA / 'sources.json'), 'sequence_evidence': sequence,
                  'scope': route['scope'], 'unresolved': route['unresolved']}
    return model, parent, provenance


def simulate(request, *, model=None, parent=None):
    """Maximize secretion with explicit flux caps and a growth-retention floor.

    Flux caps express hypothetical reaction capacities in mmol/gDW/h. Input
    inducer concentrations require an independent calibration before use here.
    """
    inputs = ProductionScenario.model_validate(request)
    if model is None:
        model, parent, _ = load_model()
    if parent is None:
        raise ValueError('A supplied model requires its parent registry entry')
    route = read_json(METADATA / 'route.json')
    pathway_ids = {r['id'] for r in route['reactions']}
    if set(inputs.enzyme_caps) - pathway_ids:
        raise ValueError('Unknown pathway reaction in enzyme_caps')
    with model:
        for role, cap in [('glucose', inputs.glucose_cap), ('oxygen', inputs.oxygen_cap)]:
            reaction = model.reactions.get_by_id(parent['exchange_roles'][role])
            if cap is not None:
                reaction.lower_bound = max(reaction.lower_bound, -cap)
        for rid, cap in inputs.enzyme_caps.items():
            reaction = model.reactions.get_by_id(rid)
            reaction.bounds = (max(reaction.lower_bound, -cap), min(reaction.upper_bound, cap))
        if inputs.disable_mep:
            # DXP also supplies the parent's vitamin synthesis. Block the next
            # MEP-specific step to isolate IPP synthesis without removing DXP.
            model.reactions.get_by_id('DXPRIi').knock_out()
        biomass_id = parent['objectives']['growth']['reaction_id']
        biomass = model.reactions.get_by_id(biomass_id)
        model.objective = biomass
        maximum = model.optimize()
        result = {'request': inputs.model_dump(), 'unit': 'mmol/gDW/h',
                  'growth_unit': '1/h', 'growth_status': maximum.status,
                  'maximum_growth': None, 'required_growth': None,
                  'production_status': 'not_solved', 'limonene_export': None,
                  'scope': 'Conditional stoichiometric flux scenario. Measured production accuracy remains unassessed.'}
        if maximum.status != 'optimal':
            return result
        result['maximum_growth'] = float(maximum.fluxes[biomass_id])
        result['growth_consistency'] = consistency(model, maximum)
        floor = max(0, result['maximum_growth']) * inputs.growth_fraction
        result['required_growth'] = floor
        biomass.lower_bound = max(biomass.lower_bound, floor)
        export_id = route['export']['exchange_id']
        model.objective = model.reactions.get_by_id(export_id)
        solution = model.optimize()
        if solution.status == 'optimal' and inputs.parsimonious:
            solution = pfba(model)
        result['production_status'] = solution.status
        if solution.status == 'optimal':
            result.update(limonene_export=float(solution.fluxes[export_id]),
                          growth=float(solution.fluxes[biomass_id]),
                          numerical_consistency=consistency(model, solution),
                          pathway_fluxes={rid: float(solution.fluxes[rid]) for rid in sorted(pathway_ids)},
                          native_MEP_entry_reaction='DXPRIi',
                          native_MEP_entry_flux=float(solution.fluxes['DXPRIi']))
        return result
