"""Record a software-only CSV compatibility fix without replacing scientific history."""
import json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from bioforge.common import OUT,CONFIG,digest,sha,write,now
from bioforge.predict import code_hash,load
import pandas as pd,numpy as np,joblib
if __name__=='__main__':
    frozen=json.loads((OUT/'frozen_training.json').read_text());original=digest({p.name:sha(p) for p in sorted((OUT/'frozen_source_v1').glob('*.py'))})
    if original!=frozen['code_hash']:raise ValueError('Original training source snapshot mismatch')
    f=load('final_test',False); predictions=pd.read_csv(OUT/'final_predictions.csv'); differences={}
    for kind in ['mean','ridge','trees']:
        p=joblib.load(OUT/'checkpoints'/f'{kind}.joblib').predict(f[CONFIG['features']]);saved=predictions[predictions.model==kind]
        if saved.genotype.tolist()!=f.genotype.tolist():raise ValueError('Prediction identity mismatch')
        np.testing.assert_allclose(p,saved.predicted,rtol=1e-12,atol=1e-12);differences[kind]=float(np.abs(p-saved.predicted).max())
    write(OUT/'runtime_compatibility.json',dict(training_code_hash=original,runtime_code_hash=code_hash(),reason='Windows CSV newline normalization affected byte-for-byte inference rerun comparison. Compare frozen file hash plus semantic numerical predictions. No retraining, model choice, feature change, calibration change or new test scoring.',checkpoint_prediction_max_differences=differences,registered_utc=now()),freeze=True)
    print('Registered software-only compatibility patch; frozen models, predictions and scoring preserved')
