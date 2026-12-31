"""Evaluate evidence tools, frozen inference and claim/unit correctness."""

import copy
import json
from pathlib import Path
import urllib.request
import threading

import joblib
import pandas as pd
import pytest
from pydantic import ValidationError

from bioforge.common import ROOT
from bioforge.workflow import production_prediction, execute, verify_claims, pathway_evidence
from bioforge_ui.service import Workbench
from bioforge_ui.__main__ import create_server


@pytest.mark.parametrize('model', ['mean', 'ridge', 'trees'])
def test_production_prediction_reproduces_evaluated_model_and_interval(model):
    values = dict(Ara=10., Cho=200., Cuma=5., IPTG=100.)
    checkpoint = joblib.load(ROOT / f'results/production_v1/run_001/{model}.joblib')
    result = production_prediction(values | {'model': model})
    direct = checkpoint['model'].predict(pd.DataFrame([values], columns=checkpoint['features']))[0]
    assert result['prediction'] == pytest.approx(direct)
    assert result['upper'] - result['prediction'] == pytest.approx(checkpoint['radius'])
    assert result['prediction'] - result['lower'] == pytest.approx(checkpoint['radius'])
    assert result['final_labels_read'] is False
    assert 'source assay' in result['units']


@pytest.mark.parametrize('change', [{'Ara': 99.}, {'Ara': '10'}, {'Ara': float('nan')}, {'IPTG': 0.}, {'unknown': 1}, {'model': 'hybrid'}])
def test_unstudied_doses_and_unsupported_inputs_are_rejected(change):
    with pytest.raises((ValueError, ValidationError)):
        production_prediction(dict(Ara=10., Cho=200., Cuma=5., IPTG=100.) | change)


def test_inference_never_opens_original_workbook_or_final_outcomes(monkeypatch):
    original = Path.read_text
    def guarded(path, *args, **kwargs):
        assert path.name not in {'final_test_labels.csv', 'scores.json', 'ao2c00483_si_002.xlsx'}
        return original(path, *args, **kwargs)
    monkeypatch.setattr(Path, 'read_text', guarded)
    result = execute({'tool': 'production_prediction', 'arguments': dict(Ara=10., Cho=200., Cuma=5., IPTG=100.)})
    assert verify_claims(result)
    for attribute, value in [('value', result['claims'][0]['value'] + 1), ('unit', 'mmol/gDW/h'), ('field', 'result.unknown')]:
        altered = copy.deepcopy(result)
        altered['claims'][0][attribute] = value
        with pytest.raises((ValueError, KeyError)):
            verify_claims(altered)


def test_pathway_records_are_balanced_and_source_linked():
    result = pathway_evidence()
    assert len(result['records']) == 9
    assert result['scenario']['numerical_consistency']['passed']
    for record in result['records']:
        assert record['mass_charge_imbalance'] == {}
        assert record['sources'] and record['metabolites']
        assert record['thermodynamics'] == 'not experimentally assessed'
    assert next(row for row in result['records'] if row['id'] == 'BF_ATOB')['native_overlap'] == 'ACACT1r'


def test_http_production_notebook_and_units(tmp_path):
    workbench = Workbench(tmp_path)
    server = create_server(0, workbench)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    try:
        with urllib.request.urlopen(base + '/api/production') as response:
            assert json.load(response)['levels_uM']['Ara'] == [2, 10, 50]
        for tool, arguments, unit in [('production_prediction', dict(Ara=10., Cho=200., Cuma=5., IPTG=100.), 'mg/L as reported by the source assay'),
                                      ('limonene_simulation', {'parsimonious': True}, 'mmol/gDW/h')]:
            request = urllib.request.Request(base + '/api/production-tool', data=json.dumps({'tool': tool, 'arguments': arguments}).encode(), headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(request) as response:
                record = json.load(response)
            assert record['kind'] == 'production_tool'
            assert record['result']['claims'][0]['unit'] == unit
            with urllib.request.urlopen(base + '/api/download/' + record['id']) as response:
                assert json.load(response) == record
        assert len(workbench.history()) == 2
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
