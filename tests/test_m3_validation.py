"""Physical mass accounting, source-based curation and honest completion checks."""

import math

import cobra
import numpy as np
import pytest
from scipy.integrate import quad

from bioforge.m3_validation import assay_concentrations, integrate_product_mass
from bioforge.m3_validation.strain import load_strain_model
from bioforge.limonene import load_model
from bioforge.common import ROOT
from bioforge.foundation.registry import load_registered_model
from bioforge.foundation.storage import read_json
from bioforge.m3_validation.execution import growth_assessment


def test_flux_to_mass_agrees_with_analytical_integrals_and_quadrature():
    # q=1+t, X=2+t, V=.01 gives integral .01*(4+6+8/3) over 0..2.
    expected = .01 * (4 + 6 + 8 / 3) * 136.24
    actual = integrate_product_mass([0, 2], [1, 3], [2, 4], [.01, .01], molecular_weight_mg_mmol=136.24)
    assert actual == pytest.approx(expected)
    # Vary all three factors. Independent adaptive quadrature checks the
    # cubic product and catches trapezoidal endpoint multiplication.
    expected = quad(lambda t: (1 + t) * (4 - t) * (.02 - .005 * t), 0, 2)[0] * 136.24
    actual = integrate_product_mass([0, 2], [1, 3], [4, 2], [.02, .01], molecular_weight_mg_mmol=136.24)
    refined = integrate_product_mass([0, 1, 2], [1, 2, 3], [4, 3, 2], [.02, .015, .01], molecular_weight_mg_mmol=136.24)
    assert actual == pytest.approx(expected)
    assert refined == pytest.approx(actual)
    assert integrate_product_mass([0, 48], [0, 0], [1, 2], [.005, .005], molecular_weight_mg_mmol=136.24) == 0


@pytest.mark.parametrize('time,rate,biomass,volume', [
    ([0], [1], [1], [1]), ([0, 0], [1, 1], [1, 1], [1, 1]),
    ([0, 1], [1], [1, 1], [1, 1]), ([0, 1], [1, math.nan], [1, 1], [1, 1]),
    ([0, 1], [1, 1], [-1, 1], [1, 1]), ([0, 1], [1, 1], [1, 1], [1, 0]),
    ([0, 1], [-1, 1], [1, 1], [1, 1]), ([[0, 1]], [[1, 1]], [[1, 1]], [[1, 1]])])
def test_invalid_or_missing_measurement_trajectories_fail(time, rate, biomass, volume):
    with pytest.raises(ValueError):
        integrate_product_mass(time, rate, biomass, volume, molecular_weight_mg_mmol=136.24)


def test_recovery_initial_inventory_dilution_and_reporting_basis():
    inputs = dict(formed_product_mg=2, new_product_recovery_fraction=.5,
                  initial_product_mg=1, initial_product_retained_fraction=.25,
                  overlay_volume_L=.001, dilution_factor=10,
                  culture_reference_volume_L=.005, reporting_basis='vial')
    result = assay_concentrations(**inputs)
    assert result['recovered_product_mg'] == 1.25
    assert result['concentrations_mg_L'] == {'overlay': 1250, 'vial': 125, 'recovered_culture_equivalent': 250}
    assert result['conditional_concentration_mg_L'] == 125
    for invalid in [dict(reporting_basis='unknown'), dict(new_product_recovery_fraction=1.1),
                    dict(initial_product_retained_fraction=-.1), dict(overlay_volume_L=0),
                    dict(dilution_factor=.5), dict(formed_product_mg=math.inf)]:
        with pytest.raises(ValueError):
            assay_concentrations(**(inputs | invalid))
    incomplete = inputs.copy()
    incomplete.pop('initial_product_mg')
    with pytest.raises(TypeError):
        assay_concentrations(**incomplete)
    # Algebraic non-identifiability remains even with a correct calculator.
    mass_a = integrate_product_mass([0, 1], [2, 2], [1, 1], [1, 1], molecular_weight_mg_mmol=1)
    mass_b = integrate_product_mass([0, 1], [1, 1], [2, 2], [1, 1], molecular_weight_mg_mmol=1)
    assert mass_a == mass_b


def test_source_strain_derivative_obeys_gpr_and_preserves_historical_model():
    historical, _, _ = load_model()
    before = cobra.io.to_json(historical)
    strain, _, report = load_strain_model()
    assert report['gene_mappings'] == {'glvC': 'b3683', 'tnaA': 'b3708'}
    assert strain.reactions.TRPAS2.bounds == (0, 0)
    # Shared functions retain their other isozymes; a gene disruption is not
    # equivalent to deleting every reaction containing that gene.
    assert strain.reactions.CYSDS.bounds == historical.reactions.CYSDS.bounds
    assert strain.reactions.SERD_L.bounds == historical.reactions.SERD_L.bounds
    assert np.isfinite(strain.optimize().objective_value)
    assert historical.reactions.TRPAS2.bounds != (0, 0)
    assert cobra.io.to_json(historical) == before


def test_failed_assessment_restores_model_and_solver_settings(monkeypatch):
    model, entry = load_registered_model('iML1515')
    before = cobra.io.to_json(model)
    tolerance = model.solver.configuration.tolerances.feasibility
    plan = read_json(ROOT / 'data/m3_resolution_v1/plan.json')['external_growth_assessment']
    def interrupted_solve(*args, **kwargs):
        raise RuntimeError('interrupted test solve')
    monkeypatch.setattr(model, 'optimize', interrupted_solve)
    with pytest.raises(RuntimeError, match='interrupted test solve'):
        growth_assessment(model, entry, plan)
    assert cobra.io.to_json(model) == before
    assert model.solver.configuration.tolerances.feasibility == tolerance
