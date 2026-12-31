"""Explicit mass/assay calculations for M3; experimental inputs are required."""

import math
from itertools import product

import numpy as np


def integrate_product_mass(time_h, formation_mmol_gDW_h, biomass_gDW_L,
                           culture_volume_L, *, molecular_weight_mg_mmol):
    """Integrate MW * q * X * V over the supplied observation interval.

    q, X and V are separately linear between samples. Their product is cubic,
    so simply applying a trapezoidal rule to the endpoint products is biased.
    No extrapolation, growth model or measured calibration is inferred.
    """
    arrays = [np.asarray(v, dtype=float) for v in
              (time_h, formation_mmol_gDW_h, biomass_gDW_L, culture_volume_L)]
    if any(v.ndim != 1 for v in arrays) or len(arrays[0]) < 2:
        raise ValueError('Require one-dimensional trajectories with at least two samples')
    if any(len(v) != len(arrays[0]) for v in arrays):
        raise ValueError('Trajectories must use the same sample times and lengths')
    if any(not np.isfinite(v).all() for v in arrays):
        raise ValueError('All trajectory values must be finite')
    time, rate, biomass, volume = arrays
    if np.any(time < 0) or np.any(np.diff(time) <= 0):
        raise ValueError('Time must be nonnegative and strictly increasing')
    if np.any(rate < 0) or np.any(biomass < 0) or np.any(volume <= 0):
        raise ValueError('Require nonnegative formation/biomass and positive culture volume')
    if not math.isfinite(molecular_weight_mg_mmol) or molecular_weight_mg_mmol <= 0:
        raise ValueError('Molecular weight must be finite and positive in mg/mmol')
    pieces = []
    for i, duration in enumerate(np.diff(time)):
        # Nonnegative Bernstein-basis terms avoid cancellation when all
        # three trajectories fall steeply. The integral of s^k(1-s)^(3-k)
        # on [0,1] is 1/4 for k=0,3 and 1/12 for k=1,2.
        terms = []
        with np.errstate(over='ignore', invalid='ignore'):
            for a, b, c in product((0, 1), repeat=3):
                weight = .25 if a + b + c in (0, 3) else 1 / 12
                terms.append(float(rate[i + a] * biomass[i + b] * volume[i + c] * weight))
        try:
            integral = duration * math.fsum(terms)
        except OverflowError as exc:
            raise ValueError('Trajectory integration is outside finite numerical range') from exc
        if not math.isfinite(integral) or integral < 0:
            raise ValueError('Trajectory integration is outside finite numerical range')
        pieces.append(integral)
    try:
        result = molecular_weight_mg_mmol * math.fsum(pieces)
    except OverflowError as exc:
        raise ValueError('Integrated product mass must be finite') from exc
    if not math.isfinite(result):
        raise ValueError('Integrated product mass must be finite')
    return result


def assay_concentrations(*, formed_product_mg, new_product_recovery_fraction,
                         initial_product_mg, initial_product_retained_fraction,
                         overlay_volume_L, dilution_factor,
                         culture_reference_volume_L, reporting_basis):
    """Return conditional physical concentrations with an explicit assay basis.

    Recovery and retention describe the mass retained in the analysed overlay.
    They must include relevant losses before vial dilution. The culture value
    is recovered mass divided by reference culture volume; it is not total
    biological production unless recovery is established appropriately.
    """
    values = (formed_product_mg, new_product_recovery_fraction, initial_product_mg,
              initial_product_retained_fraction, overlay_volume_L, dilution_factor,
              culture_reference_volume_L)
    if any(not math.isfinite(v) for v in values):
        raise ValueError('Assay inputs must all be supplied and finite')
    if min(formed_product_mg, initial_product_mg) < 0:
        raise ValueError('Product masses must be nonnegative')
    if not (0 <= new_product_recovery_fraction <= 1 and 0 <= initial_product_retained_fraction <= 1):
        raise ValueError('Recovery and retention fractions must lie between zero and one')
    if min(overlay_volume_L, culture_reference_volume_L) <= 0 or dilution_factor < 1:
        raise ValueError('Require positive volumes and dilution factor at least one')
    try:
        recovered = math.fsum([formed_product_mg * new_product_recovery_fraction,
                               initial_product_mg * initial_product_retained_fraction])
    except OverflowError as exc:
        raise ValueError('Recovered product mass must be finite') from exc
    concentrations = {'overlay': recovered / overlay_volume_L,
                      'vial': (recovered / overlay_volume_L) / dilution_factor,
                      'recovered_culture_equivalent': recovered / culture_reference_volume_L}
    if reporting_basis not in concentrations:
        raise ValueError('An identified reporting basis is required: ' + ', '.join(concentrations))
    if not all(math.isfinite(value) for value in [recovered, *concentrations.values()]):
        raise ValueError('Assay calculation is outside finite numerical range')
    return {'recovered_product_mg': recovered, 'concentrations_mg_L': concentrations,
            'reporting_basis': reporting_basis,
            'conditional_concentration_mg_L': concentrations[reporting_basis],
            'scope': 'Conditional mass balance with supplied inputs; original-study reporting basis remains unconfirmed.'}
