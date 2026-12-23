"""M2 acceptance tests on the audited design split and registered model sources."""

import json
import math

import openpyxl
import pytest
from pydantic import ValidationError

from bioforge.foundation import ingestion, registry
from bioforge.foundation.identifiers import AliasIndex, gene_candidates, reference_gene_candidates
from bioforge.foundation.schema import Outcome, Quantity
from bioforge.foundation.simulation import simulate
from bioforge.foundation.storage import DERIVED, METADATA, PROTOCOL, RAW, read_json


@pytest.fixture(scope='module')
def models():
    return {model_id: registry.load_registered_model(model_id) for model_id in ('iML1515', 'iJN1463', 'yeast_7_6_archive')}


def test_units_preserve_dimension_and_original_value():
    quantity = Quantity.from_original(2.5, 'g/L')
    assert quantity.original_value == 2.5 and quantity.original_unit == 'g/L'
    assert quantity.standardized_value == 2500 and quantity.standardized_unit == 'mg/L'
    inducer = Quantity.from_original(10, 'micromolar')
    assert inducer.standardized_value == 10 and inducer.standardized_unit == 'umol/L'
    with pytest.raises(ValueError, match='Unsupported unit'):
        Quantity.from_original(1, 'arbitrary guessed concentration')
    with pytest.raises(ValueError):
        Quantity.from_original(float('nan'), 'mg/L')
    with pytest.raises(ValidationError, match='Outcome unit'):
        Outcome(outcome_type='assay_concentration', measurement_kind='measured',
                quantity=Quantity.from_original(1, 'mmol/gDW/h'), measurement_time=None,
                time_basis=None, measurement_basis='fixture')


def test_registry_reuses_pinned_model_and_distinguishes_parent_reference(models):
    ecoli, e = models['iML1515']
    putida, p = models['iJN1463']
    yeast, y = models['yeast_7_6_archive']
    assert (ecoli.id, putida.id, yeast.id) == ('iML1515', 'iJN1463', 'model')
    assert e['organism']['assembly_accession'] == 'GCF_000005845.2'
    assert p['genome_evidence']['assembly_accession'] == 'GCF_000007565.2'
    assert y['organism']['assembly_accession'] is None
    assert e['structure']['source_objective'] == {'BIOMASS_Ec_iML1515_core_75p37M': 1.0}
    assert p['structure']['source_objective'] == {'BIOMASS_KT2440_WT3': 1.0}
    assert 'limonene' not in e['objectives']
    assert e['structure']['medium']['uptake_caps']['EX_glc__D_e'] == 10.0
    assert p['structure']['medium']['uptake_caps']['EX_glc__D_e'] == 6.0
    with pytest.raises(ValueError, match='Unknown or ambiguous'):
        registry.load_registered_model('../unknown-model')


def test_identifier_mappings_preserve_ambiguity_and_strain_scope(models):
    aliases = AliasIndex('compound')
    assert aliases.resolve('BiGG', 'glc__D')['resolved_id'] == 'cpd00027'
    ammonium = aliases.resolve('BiGG', 'nh4')
    assert ammonium['status'] == 'ambiguous' and ammonium['resolved_id'] is None
    assert len(ammonium['candidates']) == 3
    assert aliases.resolve('wrong_namespace', 'glc__D')['status'] == 'unresolved'
    ml, _ = models['iML1515']
    pp, entry = models['iJN1463']
    assert gene_candidates(ml, 'atoB')['resolved_id'] == 'b2224'
    assert gene_candidates(pp, 'atoB')['resolved_id'] == 'PP_3123'
    assert reference_gene_candidates(entry, 'PP_3123')['resolved_id'] == 'PP_RS16285'
    mappings = read_json(METADATA / 'identifier_mappings.json')
    assert not mappings['models']['iML1515']['limonene_model_candidates']
    assert 'unresolved' in mappings['product']['assignment']
    putida_pgi = next(g for g in mappings['models']['iJN1463']['genes'] if g['reported_name'] == 'pgi')
    assert 'PP_1808' in putida_pgi['model_identity']['candidates']


def test_ingestion_exact_group_split_and_no_materialized_final_labels():
    manifest = ingestion.build_dataset()
    assert manifest == ingestion.build_dataset()
    directory = DERIVED / ingestion.BENCHMARK
    assert not any(path.name.startswith('final_test') and path.name != 'final_test_features.csv' for path in directory.iterdir())
    frames = {s: ingestion.load_partition(s, include_labels=(s != 'final_test')) for s in ingestion.SPLITS}
    assert [len(frames[s]) for s in ingestion.SPLITS] == [57, 12, 12]
    ids = [set(frames[s]['design_id']) for s in ingestion.SPLITS]
    assert sum(map(len, ids)) == len(set.union(*ids)) == 81
    assert list(frames['final_test'].columns) == ['design_id', *ingestion.FEATURES]
    assert list(frames['development'].columns) == ['design_id', *ingestion.FEATURES, ingestion.TARGET]
    with pytest.raises(PermissionError, match='Final labels'):
        ingestion.load_partition('final_test', include_labels=True)
    with pytest.raises(ValueError, match='Unknown split'):
        ingestion.load_partition('../final_test')
    record = json.loads((directory / 'development_records.jsonl').read_text(encoding='utf-8').splitlines()[0])
    assert record['context']['organism']['assembly_accession'] is None
    assert record['context']['organism']['parent_reference_assembly'] == 'GCF_000005845.2'
    assert record['outcome']['quantity']['original_unit'] == 'mg/L'
    assert record['batch_id'] is None and record['biological_replicate_id'] is None
    protocol = read_json(PROTOCOL / 'protocol.json')
    workbook = openpyxl.load_workbook(RAW / protocol['source_file'], read_only=True, data_only=True)
    try:
        design = next(g for g in read_json(PROTOCOL / 'split_manifest.json')['groups'] if g['split'] == 'development')
        values = [row[4] for number, row in enumerate(workbook[protocol['sheet']].values, 1)
                  if number in design['source_rows'] and isinstance(row[4], (float, int))]
        assert len(values) == design['eligible_observations']
        label = frames['development'].set_index('design_id').loc[design['design_id'], ingestion.TARGET]
        assert label == pytest.approx(math.fsum(values) / len(values))
    finally:
        workbook.close()


def test_frozen_split_rejects_mutation_and_source_row_overlap():
    protocol = read_json(PROTOCOL / 'protocol.json')
    split = read_json(PROTOCOL / 'split_manifest.json')
    rows = read_json(PROTOCOL / 'row_decisions.json')
    split['groups'][1]['source_rows'].append(split['groups'][0]['source_rows'][0])
    with pytest.raises(ValueError, match='Duplicate or invalid'):
        ingestion.verify_frozen_groups(protocol, split, rows)
    split = read_json(PROTOCOL / 'split_manifest.json')
    split['groups'][0]['split'], split['groups'][-1]['split'] = split['groups'][-1]['split'], split['groups'][0]['split']
    with pytest.raises(ValueError, match='preregistered seed'):
        ingestion.verify_frozen_groups(protocol, split, rows)


def test_model_scenarios_and_isolated_uptake_constraints():
    base = simulate({'model_id': 'iML1515'})
    changed = simulate({'model_id': 'iML1515', 'glucose_cap': 5.0, 'method': 'pfba', 'include_fva': True})
    again = simulate({'model_id': 'iML1515'})
    other = simulate({'model_id': 'iJN1463'})
    for r in (base, changed, again, other):
        assert r['status'] == 'optimal'
        assert r['numerical_consistency']['passed']
        assert r['growth'] == pytest.approx(r['maximum_growth'], abs=1e-7)
        assert 'production_titer' not in r
    assert base['growth'] == pytest.approx(again['growth'])
    assert changed['growth'] < base['growth']
    assert changed['effective_uptake_caps']['EX_glc__D_e'] == 5.0
    assert base['effective_uptake_caps']['EX_glc__D_e'] == 10.0
    assert other['effective_uptake_caps']['EX_glc__D_e'] == 6.0
    assert len(changed['exchange_ranges']) == 3
    with pytest.raises(ValidationError):
        simulate({'model_id': 'iML1515', 'glucose_cap': -1.0})
    with pytest.raises(ValidationError):
        simulate({'model_id': 'iML1515', 'objective': 'limonene'})
    with pytest.raises(ValidationError):
        simulate({'model_id': 'iML1515', 'Ara': 10})
