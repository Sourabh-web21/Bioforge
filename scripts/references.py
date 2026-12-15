"""Verify catalogue leads against Crossref, without treating metadata as evidence."""
import concurrent.futures, hashlib, html, json, pathlib, re, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw'

def verify(doi):
    p=RAW/'metadata'/ (hashlib.sha256(doi.encode()).hexdigest()[:20]+'.json')
    p.parent.mkdir(exist_ok=True)
    try:
        if not p.exists():
            with urllib.request.urlopen('https://api.crossref.org/works/'+doi,timeout=20) as r: p.write_bytes(r.read(2_000_000))
        d=json.loads(p.read_text())['message']
        return dict(doi=doi,title=d.get('title'),type=d.get('type'),published=d.get('published'),url=d.get('URL'),license=d.get('license'),status='metadata verified; passage support not inferred',sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    except Exception as e: return dict(doi=doi,status='unverified',error=str(e))

if __name__=='__main__':
    ds=json.loads((ROOT/'outputs/bioforge-datasets/datasets.json').read_text(encoding='utf-8-sig'))
    refs=json.loads((ROOT/'outputs/bioforge-literature/data.json').read_text(encoding='utf-8-sig'))
    dois=sorted({d['doi'] for d in ds if d['doi'].startswith('10.')}|{r[6] for r in refs if str(r[6]).startswith('10.')}|{'10.1038/s41467-020-17910-1'})
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: result=list(ex.map(verify,dois))
    (ROOT/'data/reference_verification.json').write_text(json.dumps(result,indent=2))
    text=(RAW/'yeast_article.html').read_text(encoding='utf-8')
    paras=[html.unescape(re.sub('<[^>]+>',' ',x)) for x in re.findall(r'<p\b[^>]*>(.*?)</p>',text,re.S)]
    (ROOT/'data/primary_passages.json').write_text(json.dumps([dict(id=f'ZP-p{i}',text=p,source='https://www.nature.com/articles/s41467-020-17910-1',doi='10.1038/s41467-020-17910-1') for i,p in enumerate(paras) if len(p)>50],indent=2))
    links=sorted(set(html.unescape(u) for u in re.findall(r'href="([^"]+MOESM[^"#]+)"',text) if 'static-content' in u))
    (ROOT/'data/supplement_links.json').write_text(json.dumps(links,indent=2))
    print('Metadata records:',len(result),'verified:',sum(r['status'].startswith('metadata') for r in result),'supplement links:',len(links))
