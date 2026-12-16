"""Pin browser dependencies locally so the UI works without a CDN connection."""
import concurrent.futures,hashlib,json,pathlib,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT/'bioforge_ui/static/vendor'
VERSION='0.187.0'
FILES={
    'three.module.js':f'https://cdn.jsdelivr.net/npm/three@{VERSION}/build/three.module.js',
    'three.core.js':f'https://cdn.jsdelivr.net/npm/three@{VERSION}/build/three.core.js',
    'OrbitControls.js':f'https://cdn.jsdelivr.net/npm/three@{VERSION}/examples/jsm/controls/OrbitControls.js',
    'THREE-LICENSE.txt':f'https://cdn.jsdelivr.net/npm/three@{VERSION}/LICENSE',
}
def fetch(item):
    name,url=item; p=DEST/name
    if not p.exists():
        with urllib.request.urlopen(url,timeout=30) as r:body=r.read(4_000_001)
        if len(body)>4_000_000:raise ValueError('Dependency file exceeds budget')
        p.write_bytes(body)
    return dict(file=name,url=url,version=VERSION,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as ex:records=list(ex.map(fetch,FILES.items()))
    (DEST/'manifest.json').write_text(json.dumps(records,indent=2))
    print('Pinned Three.js',VERSION,'bytes:',sum(x['bytes'] for x in records))
