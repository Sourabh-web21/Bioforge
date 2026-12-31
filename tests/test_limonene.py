"""Scientific and entry-point checks for the conditional pathway extension."""

import json
import hashlib
import io

import cobra
import pytest
from pydantic import ValidationError

from bioforge.common import ROOT
from bioforge.foundation.registry import load_registered_model
from bioforge.foundation.storage import read_json
from bioforge.limonene import ProductionScenario, load_model, simulate
from bioforge.limonene import evidence
from bioforge.limonene.execution import net_reaction


@pytest.fixture(scope='module')
def extension():
    return load_model()


def test_every_added_step_and_complete_route_balance(extension):
    model, _, provenance = extension
    route = read_json(evidence.METADATA / 'route.json')
    assert len(route['reactions']) == 9
    for spec in route['reactions']:
        reaction = model.reactions.get_by_id(spec['id'])
        assert not reaction.check_mass_balance()
        assert reaction.gene_reaction_rule.startswith('plasmid_')
    assert not model.reactions.get_by_id('BF_LIMt').check_mass_balance()
    net = net_reaction(model, route)['stoichiometry']
    assert net == {'accoa_c': -6, 'coa_c': 6, 'h2o_c': -2, 'nadph_c': -4,
                   'nadp_c': 4, 'atp_c': -6, 'adp_c': 6, 'pi_c': 2, 'co2_c': 2,
                   'ppi_c': 2, 'bf_lims_c': 1}
    assert provenance['sequence_evidence']['translated_length'] == 543
    assert provenance['sequence_evidence']['matching_positions'] == 542
    assert provenance['sequence_evidence']['differences'] == [
        {'position_1based': 540, 'supplement': 'A', 'PDB_2ONG': 'E'}]


def test_native_network_is_preserved_and_scenarios_are_isolated(extension):
    model, entry, _ = extension
    parent, _ = load_registered_model('iML1515')
    for reaction in parent.reactions:
        added = model.reactions.get_by_id(reaction.id)
        assert added.reaction == reaction.reaction
        assert added.bounds == reaction.bounds
        assert added.gene_reaction_rule == reaction.gene_reaction_rule
    original = cobra.io.to_json(model)
    baseline = simulate({'parsimonious': True}, model=model, parent=entry)
    assert baseline['production_status'] == 'optimal' and baseline['limonene_export'] > 0
    assert baseline['numerical_consistency']['passed']
    assert baseline['growth'] >= baseline['required_growth'] - 1e-7
    assert simulate({'enzyme_caps': {'BF_LS': 0}}, model=model, parent=entry)['limonene_export'] == pytest.approx(0, abs=1e-7)
    with model:
        model.reactions.get_by_id('BF_LIMt').knock_out()
        assert simulate({}, model=model, parent=entry)['limonene_export'] == pytest.approx(0, abs=1e-7)
    assert cobra.io.to_json(model) == original
    repeated = simulate({'parsimonious': True}, model=model, parent=entry)
    assert repeated['limonene_export'] == pytest.approx(baseline['limonene_export'], abs=1e-7)


def test_native_mep_bypass_and_mva_dependency(extension):
    model, entry, _ = extension
    mva = simulate({'disable_mep': True}, model=model, parent=entry)
    assert mva['maximum_growth'] > 0
    assert mva['limonene_export'] > 0 and abs(mva['native_MEP_entry_flux']) < 1e-7
    assert mva['native_MEP_entry_reaction'] == 'DXPRIi'
    native = simulate({'enzyme_caps': {'BF_HMGS': 0}}, model=model, parent=entry)
    assert native['limonene_export'] > 0 and native['native_MEP_entry_flux'] > 0
    blocked = simulate({'disable_mep': True, 'enzyme_caps': {'BF_HMGS': 0}}, model=model, parent=entry)
    assert blocked['production_status'] != 'optimal' or abs(blocked['limonene_export']) < 1e-7


def test_invalid_units_and_capacities_are_rejected(extension):
    for invalid in [{'Ara': 10}, {'growth_fraction': 1.1}, {'oxygen_cap': float('nan')},
                    {'enzyme_caps': {'BF_HMGR': -1}}, {'enzyme_caps': {'BF_HMGS': float('inf')}}]:
        with pytest.raises(ValidationError):
            ProductionScenario.model_validate(invalid)
    model, parent, _ = extension
    with pytest.raises(ValueError, match='Unknown pathway'):
        simulate({'enzyme_caps': {'guessed': 1}}, model=model, parent=parent)


def test_changed_source_is_detected(tmp_path, monkeypatch):
    monkeypatch.setattr(evidence, 'RAW', tmp_path)
    (tmp_path / 'supplement_metadata.json').write_text('{}')
    with pytest.raises(ValueError, match='Missing or changed evidence'):
        evidence.sources()


def test_source_restore_publishes_complete_verified_bytes(tmp_path, monkeypatch):
    raw, metadata = tmp_path / 'raw', tmp_path / 'metadata'
    metadata.mkdir()
    body = b'pinned evidence'
    manifest = {'files': [{'file': 'snapshot', 'url': 'https://example.invalid/snapshot',
                           'sha256': hashlib.sha256(body).hexdigest()}]}
    (metadata / 'sources.json').write_text(json.dumps(manifest))
    monkeypatch.setattr(evidence, 'RAW', raw)
    monkeypatch.setattr(evidence, 'METADATA', metadata)
    monkeypatch.setattr(evidence, 'urlopen', lambda *args, **kwargs: io.BytesIO(body))
    evidence.sources(restore=True)
    assert (raw / 'snapshot').read_bytes() == body
    assert list(raw.iterdir()) == [raw / 'snapshot']
    evidence.sources(restore=True)
    (raw / 'snapshot').unlink()
    monkeypatch.setattr(evidence, 'urlopen', lambda *args, **kwargs: io.BytesIO(b'changed'))
    with pytest.raises(ValueError, match='differs from the pinned'):
        evidence.sources(restore=True)
    assert not list(raw.iterdir())
