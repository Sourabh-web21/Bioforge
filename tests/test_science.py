"""Synthetic fixtures test software behavior, never biological accuracy."""
import json
import cobra
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from bioforge.common import metrics,validate_features,molar_yield,resolve_identifier,CONFIG,DATA,OUT,sha
from bioforge.audit import disjoint,verify_raw
from bioforge.iteration import Oracle,choose
from bioforge.reasoning import execute,verify,retrieval,Request
from bioforge.predict import pipeline,load
from bioforge.metabolic import consistency

def test_metric_hand_calculation():
    m=metrics([1,2,3],[2,2,2]); assert m['mae']==pytest.approx(2/3); assert m['rmse']==pytest.approx(np.sqrt(2/3)); assert m['bias']==0; assert m['r2']==0; assert m['spearman'] is None

def test_trusted_metrics_and_tied_ranks():
    y=[1,1,3,5];p=[2,1,2,6];m=metrics(y,p)
    assert m['mae']==mean_absolute_error(y,p);assert m['rmse']==pytest.approx(np.sqrt(mean_squared_error(y,p)));assert m['r2']==r2_score(y,p);assert 0<m['spearman']<1

@pytest.mark.parametrize('y,p',[([],[]),([1],[1,2]),([float('nan')],[2])])
def test_invalid_metrics(y,p):
    with pytest.raises(ValueError): metrics(y,p)

def test_constant_target(): assert metrics([2,2],[1,3])['r2'] is None

def test_molecular_weight_and_signs():
    assert molar_yield(2,-10,204.23,180.156)==pytest.approx(.2267257266)
    with pytest.raises(ValueError): molar_yield(2,10,204,180)

def test_identifier_ambiguity():
    assert resolve_identifier({'a':['r1']},'a')=='r1'
    with pytest.raises(ValueError): resolve_identifier({'a':['r1','r2']},'a')

@pytest.mark.parametrize('column',['target','OD','strain','measured_uptake'])
def test_feature_availability(column):
    with pytest.raises(ValueError):validate_features(pd.DataFrame({column:[1]}))

def test_leakage_rejected():
    d=pd.DataFrame(dict(genotype=['a','a'],strain=['x','x'],replicate=['1','1'],study=['s','s'],split=['development','final_test']))
    with pytest.raises(ValueError): disjoint(d)

def test_missing_provenance_rejected():
    d=pd.DataFrame(dict(genotype=['a'],strain=['x'],replicate=[None],study=['s'],split=['development']))
    with pytest.raises(ValueError): disjoint(d)

def test_hidden_labels_budget_and_duplicate_access():
    o=Oracle({'a':4,'b':8},1)
    with pytest.raises(PermissionError): o.peek('b')
    assert o.query('a')==4
    with pytest.raises(ValueError):o.query('a')
    with pytest.raises(ValueError):o.query('b')

def toy_model():
    m=cobra.Model('fixture');a=cobra.Metabolite('a_c',compartment='c');s=cobra.Reaction('source');s.bounds=(0,1);s.add_metabolites({a:1});b=cobra.Reaction('growth');b.add_metabolites({a:-1});b.gene_reaction_rule='geneA and geneB';m.add_reactions([s,b]);m.objective=b;return m

def test_feasibility_gpr_and_context():
    m=toy_model(); assert m.slim_optimize()==1; assert consistency(m,m.optimize())['passed']
    with m:
        m.genes.get_by_id('geneA').knock_out();assert m.slim_optimize()==0
    assert m.slim_optimize()==1
    with m:
        m.reactions.source.upper_bound=0;m.reactions.growth.lower_bound=.5
        assert m.optimize().status=='infeasible'
    assert m.slim_optimize()==1

def test_preprocessor_training_boundary():
    p,_=pipeline('ridge'); x=pd.DataFrame({k:['A','B','A'] for k in CONFIG['features']});p.fit(x,[1,2,1]);before=[v.copy() for v in p['encode'].categories_];p.predict(pd.DataFrame({k:['NEW'] for k in CONFIG['features']}))
    assert all(np.array_equal(a,b) for a,b in zip(before,p['encode'].categories_))

@pytest.mark.parametrize('tool_request',[{'tool':'shell','source':'data_audit.json','field':'genotypes'},{'tool':'read_result','source':'../data/final_test_labels.csv','field':'target'},{'tool':'read_result','source':'data_audit.json','field':'genotypes','command':'bad'}])
def test_reasoning_allowlist(tool_request):
    with pytest.raises((ValueError,KeyError)):execute(tool_request)

def test_retrieval_exclusion():
    with pytest.raises(ValueError):retrieval([dict(role='final_test',contains_outcomes=True,passage='answer',doi_verified=True)])
    with pytest.raises(ValueError):retrieval([dict(role='background',passage='unknown',doi_verified=True)])

def test_unsupported_numeric_claim():
    if not (OUT/'data_audit.json').exists():pytest.skip('audit not executed')
    with pytest.raises(ValueError):verify(dict(source='data_audit.json',field='genotypes',value=-100))

def test_audit_artifacts():
    if not (DATA/'derived_manifest.json').exists():pytest.skip('audit not executed')
    verify_raw(); d=pd.read_csv(DATA/'derived_replicates.csv');disjoint(d)
    assert d.groupby('genotype').split.nunique().eq(1).all()
    for f,h in json.loads((DATA/'derived_manifest.json').read_text()).items():assert sha(DATA/f)==h
    assert not load('final_test',labels=False).columns.isin(['target']).any()
    with pytest.raises(ValueError):load('final_test',labels=True)

def test_fold_logs_disjoint():
    if not (OUT/'training_logs.json').exists():pytest.skip('training not executed')
    for row in json.loads((OUT/'training_logs.json').read_text()):
        if 'fold' in row:assert not set(row['training_genotypes'])&set(row['validation_genotypes'])

def test_saved_predictions_metrics_consistent():
    if not (OUT/'final_metrics.json').exists():pytest.skip('scoring not executed')
    p=pd.read_csv(OUT/'final_scored_predictions.csv'); m=json.loads((OUT/'final_metrics.json').read_text())['results']
    for k,g in p.groupby('model'):assert metrics(g.target,g.predicted)['mae']==pytest.approx(m[k]['mae'])

def test_frozen_inference_idempotent():
    if not (OUT/'prediction_manifest.json').exists():pytest.skip('inference not executed')
    from bioforge.predict import infer
    before={p.name:sha(p) for p in [OUT/'final_predictions.csv',OUT/'prediction_manifest.json',OUT/'test_access.json']}
    infer()
    assert before=={p.name:sha(p) for p in [OUT/'final_predictions.csv',OUT/'prediction_manifest.json',OUT/'test_access.json']}
