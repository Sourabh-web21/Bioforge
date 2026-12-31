"""Check cited support, source isolation, deterministic plans and common-floor routes."""

import copy

import pytest

from bioforge.m5 import execute, plan_and_execute
from bioforge.m5.claims import assess
from bioforge.m5.evidence import corpus
from bioforge.m5.routes import compare_routes


def test_retrieval_is_source_bound_and_never_invents_an_answer():
    result = execute({'tool': 'retrieve_evidence', 'arguments': {'query': 'HMGR NADPH'}})
    assert result['result']['results'][0]['id'] == 'rxn:BF_HMGR'
    for document in result['result']['results']:
        assert document['sources'] and document['locator'] and document['semantic_scope']
    result = execute({'tool': 'retrieve_evidence', 'arguments': {'query': 'zebrafish embryogenesis'}})
    assert result['result']['results'] == []


def test_corpus_construction_does_not_parse_reference_judgments(monkeypatch):
    from bioforge.m5 import evidence
    original = evidence.read_json
    def guarded(path):
        assert path.name != 'reference_judgments.json'
        return original(path)
    monkeypatch.setattr(evidence, 'read_json', guarded)
    result = corpus()
    assert result['reference_judgments_used_to_build_index'] is False
    assert all(not row['contains_measured_production_outcomes'] for row in result['documents'])


def test_citation_and_scope_determine_support_not_keyword_similarity():
    claim = {'subject': 'BF_HMGR', 'predicate': 'model_cofactor', 'value': 'NADPH', 'citations': ['rxn:BF_HMGR']}
    assert assess(claim)['label'] == 'supported'
    assert assess(claim | {'value': 'NADH'})['label'] == 'contradicted'
    assert assess(claim | {'citations': ['rxn:BF_LS']})['label'] == 'insufficient_evidence'
    assert assess(claim | {'predicate': 'experimental_catalytic_capacity'})['label'] == 'insufficient_evidence'
    assert assess(claim | {'value': True})['label'] == 'contradicted'
    with pytest.raises(ValueError):
        assess(claim | {'citations': ['../../final_test_labels.csv']})


@pytest.mark.parametrize('change', [{'value': float('nan')}, {'value': 10 ** 1000}, {'citations': []},
                                   {'citations': ['rxn:BF_HMGR', 'rxn:BF_HMGR']}, {'command': 'shell'}])
def test_invalid_claims_are_validation_failures(change):
    claim = {'subject': 'BF_HMGR', 'predicate': 'model_cofactor', 'value': 'NADPH', 'citations': ['rxn:BF_HMGR']}
    with pytest.raises(ValueError):
        assess(claim | change)


def test_deterministic_planner_cannot_execute_unapproved_commands():
    result = plan_and_execute({'task': 'find_evidence', 'arguments': {'query': 'HMGR'}})
    assert result['provider'] == 'none' and result['external_inference_cost'] == 0
    assert result['execution']['tool'] == 'retrieve_evidence'
    for payload in [{'task': 'run_shell', 'arguments': {}},
                    {'task': 'find_evidence', 'arguments': {'query': 'HMGR', 'source': 'final_test_labels.csv'}}]:
        with pytest.raises(ValueError):
            plan_and_execute(payload)


def test_every_route_retains_same_absolute_growth_floor_and_negative_results():
    result = compare_routes()
    rows = {row['name']: row for row in result['route_conditions']}
    for row in rows.values():
        assert row['growth_floor_per_h'] == result['common_growth_floor_per_h']
        if row['status'] == 'optimal':
            assert row['growth_per_h'] >= result['common_growth_floor_per_h'] - 1e-7
            assert row['consistency']['passed'] and row['pfba_consistency']['passed']
            assert row['FVA'] is not None
    assert rows['both_entries_off']['status'] == 'infeasible'
    assert rows['both_entries_off']['limonene_export_mmol_gDW_h'] is None
    assert rows['LS_off']['limonene_export_mmol_gDW_h'] == pytest.approx(0, abs=1e-7)
    assert rows['MVA_only_DXPRIi_off']['limonene_export_mmol_gDW_h'] > 0
    assert rows['native_MEP_only_HMGS_off']['limonene_export_mmol_gDW_h'] > 0
    assert result['base_model_mutation_check'] == 'passed'
    assert result['gene_case']['after_bounds']['TRPAS2'] == [0, 0]
    assert result['unassessable_gene_case']['status'] == 'absent_from_model_GPR_coverage'


def test_result_publication_retries_a_transient_lock_and_never_overwrites(tmp_path, monkeypatch):
    from bioforge.m5 import assessment
    stage, output = tmp_path / 'stage', tmp_path / 'published'
    stage.mkdir()
    (stage / 'evidence.json').write_text('complete evidence')
    original = assessment.os.rename
    attempts = []
    def locked_once(source, target):
        attempts.append(1)
        if len(attempts) == 1:
            raise PermissionError('transient file scanner lock')
        return original(source, target)
    monkeypatch.setattr(assessment.os, 'rename', locked_once)
    monkeypatch.setattr(assessment.time, 'sleep', lambda delay: None)
    assessment.publish_directory(stage, output)
    assert len(attempts) == 2
    assert (output / 'evidence.json').read_text() == 'complete evidence'
    stage.mkdir()
    with pytest.raises(FileExistsError):
        assessment.publish_directory(stage, output)
    assert (output / 'evidence.json').read_text() == 'complete evidence'
