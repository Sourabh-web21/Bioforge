"""Regression checks for the assay basis and external reporter interpretation."""

import math

import pytest

from bioforge.condition_audit import assay_geometry, audit, reporter_expression


def test_dilution_and_stock_standard_have_distinct_bases():
    result = assay_geometry(50, 450, 10)
    assert result['nominal_dilution_factor'] == 10
    assert result['final_standard_if_diluent_is_stock_mg_L'] == 9
    with pytest.raises(ValueError):
        assay_geometry(0, 450, 10)
    with pytest.raises(ValueError):
        assay_geometry(50, math.nan, 10)


def test_reporter_baseline_units_and_half_saturation():
    parameters = {'ymin_RPU': 0.0036, 'ymax_RPU': 1.8, 'K_uM': 43, 'n': 1.7}
    assert reporter_expression(0, **parameters) == 0.0036
    assert reporter_expression(43, **parameters) == pytest.approx((1.8 + 0.0036) / 2)
    assert reporter_expression(1e300, **parameters) == pytest.approx(1.8)
    with pytest.raises(ValueError):
        reporter_expression(-1, **parameters)


def test_audit_keeps_unidentified_rates_and_reported_labels_explicit(tmp_path):
    report = audit(tmp_path / 'audit')
    assert report['empirical_uptake_ranges_assigned'] is False
    assert report['enzyme_flux_caps_fitted'] is False
    assert report['production_labels_rescaled'] is False
    assert report['final_scoring_repeated'] is False
    assert report['workbook_headers']['Table S2'][:5] == ['Ara', 'Cho', 'Cuma', 'IPTG', 'Limonene (mg/L)']
    assert report['measurement_bridge']['unidentified_inputs']
    assert 'ineligible' in report['closure']['M4.2']
    with pytest.raises(FileExistsError):
        audit(tmp_path / 'audit')
