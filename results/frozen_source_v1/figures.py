"""Saved-results-only figures; no fitting or parameter selection."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .common import *

def run():
    dest=OUT/'figures'; dest.mkdir(exist_ok=True); captions=[]
    def save(name,caption):
        plt.tight_layout(); plt.savefig(dest/f'{name}.png',dpi=170); plt.savefig(dest/f'{name}.svg'); plt.close(); captions.append(dict(figure=name,caption=caption))
    audit=json.loads((OUT/'data_audit.json').read_text()); a=audit['split_groups']; plt.figure(figsize=(7,4)); plt.bar(a.keys(),a.values(),color=['#217c7e','#d68b24','#355e99']); plt.ylabel('Distinct promoter genotypes'); plt.title('Frozen experimental design split')
    save('split',f"Measured reporter dataset: {audit['raw_strains']} candidate strains, {audit['excluded_strains']} excluded, {audit['eligible_strains']} eligible strains, {audit['genotypes']} distinct genotype groups in one study; counts have no error bars. Replicates remain together; shared batches limit generalization. Source: data_audit.json and split_manifest.json.")
    winner=json.loads((OUT/'frozen_training.json').read_text())['winner']; p=pd.read_csv(OUT/'final_scored_predictions.csv'); g=p[p.model==winner]
    plt.figure(figsize=(6,5)); plt.scatter(g.target,g.predicted,alpha=.75); limits=[min(g.target.min(),g.predicted.min()),max(g.target.max(),g.predicted.max())]; plt.plot(limits,limits,'k--'); plt.xlabel('Measured reporter slope (AU/h)'); plt.ylabel('Predicted reporter slope (AU/h)'); plt.title(f'Locked final cohort: {winner}')
    save('observed_predicted',f"Final-test {len(g)} genotype means, one study. Identity line; no error bars. Whole-well 6–12 h fluorescence slope, not tryptophan titer or normalized GFP synthesis. Selected on development MAE before scoring. Source: final_scored_predictions.csv.")
    plt.figure(figsize=(6,4)); plt.scatter(g.predicted,g.predicted-g.target); plt.axhline(0,color='black'); plt.xlabel('Prediction (AU/h)'); plt.ylabel('Prediction − measurement (AU/h)'); plt.title('Final cohort residuals')
    save('residuals',f"{len(g)} final-test genotype groups from one study; no error bars. Growth and batch effects may contribute to residuals. Source: final_scored_predictions.csv.")
    m=json.loads((OUT/'final_metrics.json').read_text())['results']; names=list(m); vals=[m[k]['mae'] for k in names]; ci=np.array([m[k]['mae_bootstrap_95_interval'] for k in names]).T
    plt.figure(figsize=(6,4)); plt.bar(names,vals,color='#217c7e'); plt.errorbar(names,vals,yerr=[np.array(vals)-ci[0],ci[1]-np.array(vals)],fmt='none',color='black'); plt.ylabel('MAE (AU/h)'); plt.title('Predeclared baselines, locked final cohort')
    save('baseline_errors',f"Three frozen baselines on {len(g)} final-test genotype groups, one study. Bars: genotype-weighted MAE. Error bars: 95% percentile bootstrap over genotypes (1000 draws), conditional on this study. Mean model ablates all genotype features; ridge is additive; trees allow interactions. Final outcomes did not select the model. Source: final_metrics.json.")
    fig,axes=plt.subplots(1,2,figsize=(9,4)); axes[0].bar(names,[m[k]['coverage'] for k in names]); axes[0].axhline(.8,color='black',ls='--'); axes[0].set_ylabel('Final-test empirical coverage'); axes[1].bar(names,[m[k]['mean_interval_width'] for k in names]); axes[1].set_ylabel('Mean interval width (AU/h)')
    save('intervals',f"Nominal 80% split-conformal intervals calibrated on {audit['split_groups']['calibration']} separate genotype groups; evaluated on {len(g)} final-test groups, one study. No coverage guarantee under batch/nonexchangeability shifts. No error bars. Source: calibration.json, final_metrics.json.")
    lc=pd.read_csv(OUT/'learning_curve.csv'); plt.figure(figsize=(6,4)); plt.plot(lc.n_train,lc.mae,'o-'); plt.xlabel('Development training genotypes'); plt.ylabel('Development holdout MAE (AU/h)'); plt.title('Single-fold learning curve')
    save('learning_curve',f"Training subsets and fixed {int(lc.n_validation.iloc[0])}-genotype development holdout; one study, no final-test access. Hyperparameters retuned on each training subset. No error bars; ordering and one-fold estimate can be unstable. Source: learning_curve.csv.")
    env=pd.read_csv(OUT/'production_envelope.csv'); plt.figure(figsize=(6,4)); plt.plot(env.min_growth_per_h,env.product_flux,'o-'); plt.xlabel('Minimum growth (1/h)'); plt.ylabel('Maximum tryptophan export (mmol/gDW/h)'); plt.title('Yeast model production envelope')
    save('envelope','11 simulated growth constraints in one supplied yeast network and medium; zero independent biological samples. Solver optima, no statistical error bars. Does not predict fermentation titer. Source: production_envelope.csv, medium.json.')
    sens=pd.read_csv(OUT/'sensitivity.csv'); plt.figure(figsize=(6,4))
    for cap,gp in sens.groupby('glucose_uptake_cap'): plt.plot(gp.oxygen_uptake_cap,gp.growth,'o-',label=f'glucose cap {cap}')
    plt.xscale('symlog'); plt.xlabel('Oxygen uptake cap (mmol/gDW/h)'); plt.ylabel('Model growth (1/h)'); plt.legend()
    save('sensitivity','12 computational scenarios, zero biological samples. Glucose and oxygen uptake caps vary; other supplied bounds fixed. Infeasible solves appear as missing values. No error bars. Source: sensitivity.csv.')
    replay=pd.read_csv(OUT/'replay.csv'); plt.figure(figsize=(7,4))
    for strategy,gp in replay.groupby('strategy'):
        agg=gp.groupby('total_budget').best_observed.agg(['mean','std']); plt.plot(agg.index,agg['mean'],label=strategy); plt.fill_between(agg.index,agg['mean']-agg['std'],agg['mean']+agg['std'],alpha=.15)
    plt.xlabel('Queried genotypes, including 10 initial'); plt.ylabel('Best measured reporter slope (AU/h)'); plt.legend()
    save('replay',f"10 matched-seed replays per strategy in {audit['split_groups']['development']} measured development genotypes, one study. Equal initial designs and query budgets. Shading: ±1 seed standard deviation, not biological confidence. Tree disagreement is heuristic; does not test three-source disagreement. Source: replay.csv.")
    g.assign(abs_error=(g.predicted-g.target).abs()).sort_values('abs_error',ascending=False).head(5).to_csv(OUT/'representative_failures.csv',index=False)
    write(dest/'captions.json',captions)
