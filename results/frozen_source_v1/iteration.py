"""Restricted measured-pool replay. Selection receives queried labels only."""
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.preprocessing import OneHotEncoder
from .common import *
from .predict import load

class Oracle:
    def __init__(self,labels,budget):
        self.__labels=dict(labels); self.budget=budget; self.queried={}
    def query(self,key):
        if key not in self.__labels: raise ValueError('Candidate outside eligible pool')
        if key in self.queried: raise ValueError('Duplicate acquisition')
        if len(self.queried)>=self.budget: raise ValueError('Acquisition budget exhausted')
        self.queried[key]=self.__labels[key]
        return self.queried[key]
    def peek(self,key): raise PermissionError('Unqueried outcomes cannot be read by selector')

def choose(strategy,X,observed,remaining,seed):
    if strategy=='random': return int(np.random.default_rng(seed).choice(remaining))
    if strategy not in ['predicted_mean','uncertainty_ucb']: raise ValueError('Unknown strategy')
    known=list(observed); encoder=OneHotEncoder(handle_unknown='ignore',sparse_output=False)
    x=encoder.fit_transform(X.iloc[known]); test=encoder.transform(X.iloc[remaining])
    model=ExtraTreesRegressor(n_estimators=64,min_samples_leaf=2,random_state=seed,n_jobs=1).fit(x,[observed[k] for k in known])
    preds=np.array([tree.predict(test) for tree in model.estimators_])
    score=preds.mean(axis=0)
    if strategy=='uncertainty_ucb': score+=CONFIG['replay']['ucb_weight']*preds.std(axis=0)
    return int(remaining[np.argmax(score)])

def run():
    # Only development genotypes, never calibration or final test.
    d=load('development').sort_values('genotype').reset_index(drop=True); X=d[CONFIG['features']]
    setting=CONFIG['replay']; records=[]; events=[]
    for seed in range(setting['seeds']):
        initial=np.random.default_rng(seed).choice(len(d),setting['initial'],replace=False).tolist()
        for strategy in ['random','predicted_mean','uncertainty_ucb']:
            oracle=Oracle(enumerate(d.target),setting['initial']+setting['queries']); observed={}
            for idx in initial: observed[idx]=oracle.query(idx)
            for b in range(setting['queries']+1):
                records.append(dict(seed=seed,strategy=strategy,queries_after_initial=b,total_budget=len(observed),best_observed=max(observed.values())))
                if b==setting['queries']: break
                remaining=[i for i in range(len(d)) if i not in observed]
                idx=choose(strategy,X,observed,remaining,seed*100+b)
                observed[idx]=oracle.query(idx)
                events.append(dict(seed=seed,strategy=strategy,budget=len(observed),queried_genotype=d.iloc[idx].genotype,revealed_target=observed[idx]))
    out=pd.DataFrame(records); out.to_csv(OUT/'replay.csv',index=False); pd.DataFrame(events).to_csv(OUT/'replay_queries.csv',index=False)
    # Scorer can access pool optimum after acquisition has ended.
    summary={}
    for strategy,g in out[out.queries_after_initial==setting['queries']].groupby('strategy'):
        summary[strategy]=dict(mean_best_observed=float(g.best_observed.mean()),sd_across_seeds=float(g.best_observed.std()),mean_restricted_pool_regret=float(d.target.max()-g.best_observed.mean()),runs=len(g))
    write(OUT/'replay_summary.json',dict(results=summary,units=CONFIG['units'],pool_genotypes=len(d),studies=1,scope='retrospective development-pool reporter optimization; not mechanistic/pathway/experiment disagreement hypothesis',bias='published successfully assembled designs only; no labels for unmeasured designs',uncertainty='tree spread is heuristic disagreement, not calibrated biological uncertainty; seeds share a pool and are not independent biology',budget=setting))
    print(summary)
