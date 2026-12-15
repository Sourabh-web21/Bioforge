"""Bounded acquisition. Raw files are never silently replaced."""
import concurrent.futures, datetime, hashlib, json, pathlib, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw'
RAW.mkdir(parents=True, exist_ok=True)
REV = 'f95f7d103c4a9990446ad6ff7b1a883a0b11db07'
BASE = f'https://raw.githubusercontent.com/sorpet/Zhang_and_Petersen_et_al_2019/{REV}/'
SOURCES = {f'yeast/{f}': BASE + f for f in ['README.md','ZP_et_al.ipynb','utility_ZP.py','edd.csv.zip','ice.csv.zip','biosensor_val.csv','rec_lookup.csv']}
SOURCES.update({
 'yeast_7.6_cobra.mat': 'https://raw.githubusercontent.com/biosustain/trp-scores/ca4ac44ea8d4ab6f2cc42b227fbbf58e7d29a6dd/model/yeast_7.6_cobra.mat',
 'trp_license.txt': 'https://raw.githubusercontent.com/biosustain/trp-scores/ca4ac44ea8d4ab6f2cc42b227fbbf58e7d29a6dd/LICENSE',
 'trp_compareDist.m': 'https://raw.githubusercontent.com/biosustain/trp-scores/ca4ac44ea8d4ab6f2cc42b227fbbf58e7d29a6dd/code/compareDist.m',
 'yeast_article.html': 'https://www.nature.com/articles/s41467-020-17910-1',
 'iML1515.json': 'https://raw.githubusercontent.com/SBRG/bigg_models/master/models/iML1515.json',
 'yeast_repository.json': 'https://api.github.com/repos/sorpet/Zhang_and_Petersen_et_al_2019',
 'bigg_license.txt': 'https://raw.githubusercontent.com/SBRG/bigg_models/master/LICENSE',
})

def get(item):
    name, url = item
    p = RAW / name
    record = dict(file=name, url=url, retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    try:
        if not p.exists():
            req = urllib.request.Request(url, headers={'User-Agent':'Bioforge-research/0.1'})
            with urllib.request.urlopen(req, timeout=40) as response:
                body = response.read(20_000_001)
            if len(body) > 20_000_000: raise ValueError('20 MB per-file limit')
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(body)
        record.update(status='downloaded', bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    except Exception as e:
        record.update(status='blocked', error=str(e))
    return record

if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        records = list(ex.map(get, SOURCES.items()))
    (ROOT/'data/acquisition.json').write_text(json.dumps(records, indent=2))
    for r in records: print(r['file'], r['status'], r.get('error',''))
