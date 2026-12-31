"""Regression checks for independent calibration and frozen production artifacts."""

import numpy as np
import pytest
from cobra import Metabolite, Model, Reaction

from bioforge import production
from bioforge.common import ROOT
from bioforge.mechanistic import quality
from bioforge.production_score import verify_freeze


def test_conformal_uses_finite_sample_order_statistic():
    radius, rank = production.conformal_radius(np.arange(1, 13), np.zeros(12))
    assert rank == 11 and radius == 11
    with pytest.raises(ValueError, match='too small'):
        production.conformal_radius([1, 2], [0, 0])
    with pytest.raises(ValueError, match='finite'):
        production.conformal_radius([1, np.nan], [0, 0])
    with pytest.raises(ValueError, match='aligned'):
        production.conformal_radius([1], [0, 0])


def test_training_keeps_final_labels_inaccessible_and_freezes_inference(tmp_path, monkeypatch):
    original = production.load_partition
    calls = []

    def guarded(split, include_labels=False):
        assert split != 'final_test' or include_labels is False
        calls.append((split, include_labels))
        return original(split, include_labels)

    monkeypatch.setattr(production, 'load_partition', guarded)
    run = tmp_path / 'trained'
    report = production.train(run)
    assert calls == [('development', True), ('calibration', True), ('final_test', False)]
    assert report['final_labels_accessed'] is False
    selected = min(report['models'], key=lambda name: report['models'][name]['development_nested_oof']['mae'])
    assert selected == report['selected_using_development_only']
    for model in report['models'].values():
        held_out = []
        for fold in model['folds']:
            assert set(fold['train_groups']).isdisjoint(fold['validation_groups'])
            held_out.extend(fold['validation_groups'])
        assert len(held_out) == len(set(held_out)) == 57
        assert model['conformal_rank'] == 11
    training, predictions = verify_freeze(run)
    assert len(predictions) == 12 and training['final_labels_accessed'] is False
    with pytest.raises(FileExistsError):
        production.train(run)
    (run / 'trees.joblib').write_bytes(b'changed')
    with pytest.raises(ValueError, match='artifact changed'):
        verify_freeze(run)


def test_missing_chemistry_is_reported_as_unassessable():
    model = Model('chemistry_test')
    reaction = Reaction('unknown')
    reaction.add_metabolites({Metabolite('a', formula=None, charge=0): -1})
    model.add_reactions([reaction])
    result = quality(model)
    assert result['unassessable']['unknown']['missing_formula_or_charge'] == ['a']
    assert not result['discrepancies_including_boundary_and_biomass']
