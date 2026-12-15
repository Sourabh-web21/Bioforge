"""Nested development evaluation; separate calibration, inference and final scorer."""
import importlib.metadata, json, platform, time
import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV,GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from .common import *

def load(split,labels=True):
    expected=json.loads((DATA/'derived_manifest.json').read_text())
    for suffix in (['features','labels'] if labels and split!='final_test' else ['features']):
        p=DATA/f'{split}_{suffix}.csv'
        if sha(p)!=expected[p.name]: raise ValueError('Derived data drift')
    f=pd.read_csv(DATA/f'{split}_features.csv',dtype={x:str for x in CONFIG['features']})
    if labels:
        if split=='final_test': raise ValueError('Final labels are scorer-only')
        f=f.merge(pd.read_csv(DATA/f'{split}_labels.csv'),on='genotype',validate='one_to_one')
    return f

def pipeline(kind):
    if kind=='mean': estimator=DummyRegressor(strategy='mean'); grid={}
    elif kind=='ridge': estimator=Ridge(); grid={'model__alpha':[.1,1,10,100]}
    elif kind=='trees': estimator=ExtraTreesRegressor(n_estimators=128,random_state=CONFIG['seed'],n_jobs=1); grid={'model__max_depth':[3,None],'model__min_samples_leaf':[2,5]}
    else: raise ValueError('Unknown model')
    return Pipeline([('encode',OneHotEncoder(handle_unknown='ignore',sparse_output=False)),('model',estimator)]),grid

def search(kind,X,y,groups):
    validate_features(X)
    p,g=pipeline(kind)
    search=GridSearchCV(p,g,cv=GroupKFold(CONFIG['cv']['inner']),scoring='neg_mean_absolute_error',n_jobs=1,error_score='raise')
    search.fit(X,y,groups=groups)
    return search

def fit():
    from .audit import verify_raw,disjoint
    verify_raw(); disjoint(pd.read_csv(DATA/'derived_replicates.csv'))
    if (OUT/'frozen_training.json').exists():
        frozen=json.loads((OUT/'frozen_training.json').read_text())
        if not compatible_code(frozen): raise ValueError('Code changed after training; use a new versioned results directory')
        print('Using frozen training artifacts'); return
    d=load('development'); c=load('calibration'); X=d[CONFIG['features']]; y=d.target.to_numpy(); groups=d.genotype
    outer=GroupKFold(CONFIG['cv']['outer']); oof=[]; logs=[]; intervals={}
    (OUT/'checkpoints').mkdir(exist_ok=True)
    for kind in ['mean','ridge','trees']:
        start=time.perf_counter()
        for fold,(tr,va) in enumerate(outer.split(X,y,groups)):
            model=search(kind,X.iloc[tr],y[tr],groups.iloc[tr]); pred=model.predict(X.iloc[va])
            for idx,p in zip(va,pred): oof.append(dict(model=kind,fold=fold,genotype=d.iloc[idx].genotype,observed=y[idx],predicted=p))
            logs.append(dict(model=kind,fold=fold,training_genotypes=groups.iloc[tr].tolist(),validation_genotypes=groups.iloc[va].tolist(),parameters=model.best_params_,inner_mae=-model.best_score_,preprocessing='one-hot vocabulary fitted within each inner/outer training fold'))
        model=search(kind,X,y,groups)
        joblib.dump(model.best_estimator_,OUT/'checkpoints'/f'{kind}.joblib')
        scores=np.sort(np.abs(c.target-model.predict(c[CONFIG['features']])))
        rank=int(np.ceil((len(scores)+1)*CONFIG['interval_nominal_coverage']))
        if rank>len(scores): raise ValueError('Insufficient calibration groups for finite interval')
        intervals[kind]=float(scores[rank-1])
        logs.append(dict(model=kind,final_parameters=model.best_params_,training_seconds=time.perf_counter()-start,training_groups=len(d),calibration_groups=len(c),stopping_rule='fixed finite grid, no early stopping',seed=CONFIG['seed']))
    oof=pd.DataFrame(oof); oof.to_csv(OUT/'development_oof.csv',index=False)
    summary={k:metrics(g.observed,g.predicted) for k,g in oof.groupby('model')}
    winner=min(summary,key=lambda k:summary[k]['mae'])
    # Train-only learning curves, holding out the same final outer fold.
    tr,va=list(outer.split(X,y,groups))[-1]; curves=[]
    for fraction in [.25,.5,.75,1.0]:
        use=tr[:max(12,int(len(tr)*fraction))]
        m=search(winner,X.iloc[use],y[use],groups.iloc[use])
        curves.append(dict(n_train=len(use),mae=metrics(y[va],m.predict(X.iloc[va]))['mae'],model=winner,n_validation=len(va)))
    pd.DataFrame(curves).to_csv(OUT/'learning_curve.csv',index=False)
    write(OUT/'training_logs.json',logs)
    write(OUT/'development_metrics.json',summary)
    write(OUT/'calibration.json',dict(nominal_coverage=.8,radii=intervals,method='split conformal, genotype-level, absolute residual finite-sample order statistic; exchangeability assumption'))
    frozen=dict(winner=winner,code_hash=code_hash(),config_hash=sha(ROOT/'config.json'),split_hash=sha(DATA/'split_manifest.json'),derived_manifest_hash=sha(DATA/'derived_manifest.json'),calibration_hash=sha(OUT/'calibration.json'),data_hashes={f.name:sha(f) for f in DATA.glob('*_labels.csv') if not f.name.startswith('final_test')},checkpoint_hashes={p.name:sha(p) for p in (OUT/'checkpoints').glob('*.joblib')},environment={k:importlib.metadata.version(k) for k in ['cobra','scikit-learn','numpy','pandas','scipy','joblib']},hardware={'platform':platform.platform(),'processor':platform.processor(),'cpu_count':__import__('os').cpu_count()},python=platform.python_version(),created_utc=now())
    write(OUT/'frozen_training.json',frozen,freeze=True)
    print('Development-selected model:',winner,summary)

def code_hash(): return digest({p.name:sha(p) for p in sorted((ROOT/'bioforge').glob('*.py'))})

def compatible_code(frozen):
    current=code_hash()
    if current==frozen['code_hash']: return True
    patch=OUT/'runtime_compatibility.json'
    if not patch.exists(): return False
    record=json.loads(patch.read_text())
    snapshot=digest({p.name:sha(p) for p in sorted((OUT/'frozen_source_v1').glob('*.py'))})
    return record['training_code_hash']==frozen['code_hash']==snapshot and record['runtime_code_hash']==current

def infer():
    frozen=json.loads((OUT/'frozen_training.json').read_text()); f=load('final_test',labels=False)
    if not compatible_code(frozen) or frozen['split_hash']!=sha(DATA/'split_manifest.json') or frozen['config_hash']!=sha(ROOT/'config.json'): raise ValueError('Frozen pipeline drift')
    if frozen['derived_manifest_hash']!=sha(DATA/'derived_manifest.json') or frozen['calibration_hash']!=sha(OUT/'calibration.json'): raise ValueError('Data/calibration manifest drift')
    rows=[]; cal=json.loads((OUT/'calibration.json').read_text())
    for kind in ['mean','ridge','trees']:
        path=OUT/'checkpoints'/f'{kind}.joblib'
        if sha(path)!=frozen['checkpoint_hashes'][path.name]: raise ValueError('Checkpoint drift')
        model=joblib.load(path); validate_features(f[CONFIG['features']]); pred=model.predict(f[CONFIG['features']]); radius=cal['radii'][kind]
        rows.extend(dict(model=kind,genotype=g,predicted=float(p),lower=float(p-radius),upper=float(p+radius)) for g,p in zip(f.genotype,pred))
    frame=pd.DataFrame(rows); target=OUT/'final_predictions.csv'; body=frame.to_csv(index=False)
    if target.exists():
        manifest=json.loads((OUT/'prediction_manifest.json').read_text())
        if manifest['predictions_hash']!=sha(target): raise ValueError('Frozen prediction bytes changed')
        existing=pd.read_csv(target)
        # Windows newline translation is not a change in numerical predictions.
        pd.testing.assert_frame_equal(existing,frame,check_exact=False,rtol=1e-12,atol=1e-12)
        print('Verified checkpoint inference matches frozen predictions; original bytes preserved')
        return
    target.write_text(body)
    write(OUT/'prediction_manifest.json',dict(predictions_hash=sha(target),training_hash=sha(OUT/'frozen_training.json')),freeze=True)

def score():
    if (OUT/'test_access.json').exists():
        ledger=json.loads((OUT/'test_access.json').read_text())
        if ledger['labels_hash']!=sha(DATA/'final_test_labels.csv') or ledger['predictions_hash']!=sha(OUT/'final_predictions.csv'): raise ValueError('Scored artifacts changed')
        print('Final test already accessed; returning existing frozen score'); return
    frozen=json.loads((OUT/'frozen_training.json').read_text()); manifest=json.loads((OUT/'prediction_manifest.json').read_text())
    expected=json.loads((DATA/'derived_manifest.json').read_text())
    if frozen['derived_manifest_hash']!=sha(DATA/'derived_manifest.json') or expected['final_test_labels.csv']!=sha(DATA/'final_test_labels.csv'): raise ValueError('Final labels differ from frozen audit')
    if manifest['predictions_hash']!=sha(OUT/'final_predictions.csv') or manifest['training_hash']!=sha(OUT/'frozen_training.json'): raise ValueError('Prediction/training manifest mismatch')
    p=pd.read_csv(OUT/'final_predictions.csv'); labels=pd.read_csv(DATA/'final_test_labels.csv')
    joined=p.merge(labels,on='genotype',validate='many_to_one'); joined.to_csv(OUT/'final_scored_predictions.csv',index=False)
    result={}
    for kind,g in joined.groupby('model'):
        result[kind]=metrics(g.target,g.predicted)
        result[kind].update(coverage=float(((g.lower<=g.target)&(g.target<=g.upper)).mean()),mean_interval_width=float((g.upper-g.lower).mean()),independent_genotypes=g.genotype.nunique(),studies=1)
        rng=np.random.default_rng(CONFIG['seed']); values=[metrics(*(g.iloc[rng.integers(len(g),size=len(g))][['target','predicted']].to_numpy().T))['mae'] for _ in range(1000)]
        result[kind]['mae_bootstrap_95_interval']=np.quantile(values,[.025,.975]).tolist()
    write(OUT/'final_metrics.json',dict(units=CONFIG['units'],selected_before_scoring=frozen['winner'],results=result,uncertainty='genotype bootstrap within one study, no study-level generalization'))
    write(OUT/'test_access.json',dict(accessed_utc=now(),purpose='single frozen comparison of three predeclared baselines',labels_hash=sha(DATA/'final_test_labels.csv'),predictions_hash=sha(OUT/'final_predictions.csv'),subsequent_development='any outcome-informed changes require a new independent cohort for confirmatory claims'),freeze=True)
    print(json.dumps(result,indent=2))
