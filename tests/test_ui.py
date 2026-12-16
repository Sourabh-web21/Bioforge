"""Scientific integration and local HTTP boundaries for the user interface."""
import json,threading,urllib.request,urllib.error
import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError
from bioforge_ui.service import Workbench,SimulationInput,PredictionInput,RESULTS,sha
from bioforge_ui.__main__ import create_server

@pytest.fixture(scope='module')
def workbench(tmp_path_factory):return Workbench(tmp_path_factory.mktemp('ui-runs'))

@pytest.mark.parametrize('payload',[{'glucose':-1},{'oxygen':1001},{'growth_fraction':1.1},{'glucose':'2'},{'oxygen':float('nan')},{'objective':'titer'},{'command':'shell'},{'gene_knockouts':['YAL038W','YAL038W']}])
def test_typed_scientific_inputs(payload):
    with pytest.raises(ValidationError):SimulationInput.model_validate(payload)

def test_saved_model_metadata_and_checkpoint(workbench):
    m=workbench.metadata();assert m['reactions']==3493;assert m['genes']==909;assert m['selected_predictor']=='trees'
    assert m['promoter_options']['p1']==['01','02','03','04','05','06']
    assert m['model_sha256']==sha(RESULTS/'yeast_model.xml')

def test_live_simulation_constraint_growth_and_provenance(workbench):
    base=workbench.model();before=[r.bounds for r in base.reactions]
    run=workbench.simulation({'glucose':2.,'oxygen':10.,'growth_fraction':.5})
    r=run['result'];assert r['status']=='optimal';assert r['growth']>=r['minimum_growth']-1e-7
    assert 0<=r['glucose_uptake']<=2+1e-7;assert 0<=r['oxygen_uptake']<=10+1e-7
    assert len(r['fluxes'])==3493;assert len(r['envelope'])==9
    assert r['numerical_check']['max_abs_Sv']<1e-6
    assert before==[reaction.bounds for reaction in base.reactions]
    assert workbench.get_run(run['id'])['result']['growth']==r['growth']
    assert run['ui_source_sha256'];assert run['scientific_status']=='computational result; no physical experiment'
    ids={n['id'] for n in r['graph']['nodes']};assert all(e['source'] in ids and e['target'] in ids for e in r['graph']['edges'])
    for node in r['graph']['nodes']:
        if node['kind']=='reaction':assert node['id'][2:] in base.reactions

def test_knockout_and_no_mutation(workbench):
    run=workbench.simulation({'glucose':1.,'oxygen':10.,'objective':'growth','gene_knockouts':['YAL038W']})
    if run['result']['status']=='optimal':
        off={r.id for r in workbench.model().genes.get_by_id('YAL038W').reactions if len(r.genes)==1}
        assert all(abs(row['flux'])<1e-7 for row in run['result']['fluxes'] if row['id'] in off)
    assert workbench.model().genes.get_by_id('YAL038W').functional

def test_unknown_gene_is_validation_failure(workbench):
    before=len(workbench.history())
    with pytest.raises(ValueError):workbench.simulation({'gene_knockouts':['unknown']})
    assert len(workbench.history())==before

def test_prediction_matches_frozen_checkpoint_and_interval(workbench):
    payload=dict(p1='01',p2='07',p3='13',p4='19',p5='25',model='trees')
    run=workbench.prediction(payload);result=run['result']
    direct=workbench.estimator('trees').predict(pd.DataFrame([{k:v for k,v in payload.items() if k!='model'}]))[0]
    assert result['prediction']==pytest.approx(direct);assert result['lower']<=result['prediction']<=result['upper']
    assert result['units']=='AU/h';assert 'titer' not in result
    assert result['checkpoint_sha256']==sha(RESULTS/'checkpoints/trees.joblib')
    with pytest.raises(ValueError):workbench.prediction(dict(payload,p1='99'))

def test_ui_does_not_access_final_labels(workbench,monkeypatch):
    from pathlib import Path
    original=Path.read_text
    def guarded(path,*args,**kwargs):
        assert path.name not in ['final_test_labels.csv','final_scored_predictions.csv'],'UI inference accessed outcomes'
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'read_text',guarded)
    workbench.prediction(dict(p1='02',p2='08',p3='14',p4='20',p5='26'))

def test_run_identifiers_no_traversal(workbench):
    with pytest.raises(ValueError):workbench.get_run('../../config.json')
    with pytest.raises(FileNotFoundError):workbench.get_run('a'*32)

@pytest.fixture(scope='module')
def http_app(workbench):
    server=create_server(0,workbench);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    yield f'http://127.0.0.1:{server.server_port}'
    server.shutdown();server.server_close();thread.join(timeout=2)

def test_http_index_and_private_paths(http_app):
    with urllib.request.urlopen(http_app+'/') as r:
        assert r.status==200;assert b'Interactive 3D' in r.read();assert r.headers.get('X-Content-Type-Options')=='nosniff'
    for path in ['/config.json','/../config.json','/api/checkpoint/unknown','/reports/../../config.json']:
        with pytest.raises(urllib.error.HTTPError) as e:urllib.request.urlopen(http_app+path)
        assert e.value.code==404

def test_cross_origin_and_nonjson_requests_rejected(http_app):
    for headers,expected in [({'Content-Type':'application/json','Origin':'https://unrelated.example'},403),({'Content-Type':'text/plain'},415),({'Content-Type':'application/json','Host':'unrelated.example'},403)]:
        req=urllib.request.Request(http_app+'/api/simulate',data=b'{}',headers=headers)
        with pytest.raises(urllib.error.HTTPError) as e:urllib.request.urlopen(req)
        assert e.value.code==expected

def test_http_prediction_and_download(http_app):
    payload=dict(p1='01',p2='07',p3='13',p4='19',p5='25',model='ridge')
    req=urllib.request.Request(http_app+'/api/predict',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req) as r:record=json.load(r)
    with urllib.request.urlopen(http_app+'/api/download/'+record['id']) as r:
        downloaded=json.load(r);assert downloaded==record;assert 'attachment' in r.headers['Content-Disposition']
