import hashlib, json, pathlib, datetime
import numpy as np

ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
CONFIG=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))

def sha(path): return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def write(path,obj,freeze=False):
    path=pathlib.Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    body=json.dumps(obj,indent=2,allow_nan=False,default=lambda x: x.item() if isinstance(x,np.generic) else str(x))+'\n'
    if freeze and path.exists() and path.read_text(encoding='utf-8')!=body: raise ValueError(f'Frozen artifact changed: {path}')
    path.write_text(body,encoding='utf-8')
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()

def metrics(y,p):
    from scipy.stats import spearmanr
    y,p=np.asarray(y,dtype=float),np.asarray(p,dtype=float)
    if y.shape!=p.shape or y.ndim!=1 or len(y)==0 or not np.isfinite(y).all() or not np.isfinite(p).all(): raise ValueError('Nonempty finite paired vectors required')
    e=p-y; den=np.sum((y-y.mean())**2)
    return dict(n=len(y),mae=float(np.abs(e).mean()),rmse=float(np.sqrt(np.mean(e**2))),bias=float(e.mean()),r2=float(1-np.sum(e**2)/den) if den>0 else None,spearman=float(spearmanr(y,p).statistic) if np.ptp(y)>0 and np.ptp(p)>0 else None)

def validate_features(frame):
    if list(frame.columns)!=CONFIG['features'] or frame.isna().any().any(): raise ValueError('Only five pre-cultivation promoter identities allowed')

def resolve_identifier(mapping,key):
    hits=mapping.get(key,[])
    if len(hits)!=1: raise ValueError('Missing or ambiguous identifier')
    return hits[0]

def molar_yield(product_flux,substrate_flux,product_mw,substrate_mw):
    if substrate_flux>=0 or min(product_mw,substrate_mw)<=0 or product_flux<0: raise ValueError('Require secretion positive, uptake negative and positive molecular weights')
    return product_flux*product_mw/(-substrate_flux*substrate_mw)
