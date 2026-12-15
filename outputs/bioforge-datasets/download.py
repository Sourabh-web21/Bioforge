import json, pathlib, urllib.request, concurrent.futures
root=pathlib.Path(__file__).resolve().parent
data=json.loads((root/'datasets.json').read_text(encoding='utf-8-sig'))
def attempt(d):
    u=d['source']
    if 'pmc.ncbi.nlm.nih.gov' in u and not u.endswith('/pdf/'): u=u.rstrip('/')+'/pdf/'
    if not (u.endswith('.pdf') or u.endswith('/pdf/')):
        return d['id'], 'Not downloaded: no verified direct PDF URL', ''
    try:
        req=urllib.request.Request(u,headers={'User-Agent':'BioForge literature collection/1.0'})
        with urllib.request.urlopen(req,timeout=10) as r: body=r.read()
        if not body.startswith(b'%PDF-'): return d['id'],'Not downloaded: server did not return PDF',''
        name=d['id']+' - '+''.join(c for c in d['title'] if c not in ':?<>"/\\|*')[:150]+'.pdf'
        p=root/'papers'/name; p.parent.mkdir(exist_ok=True); p.write_bytes(body)
        return d['id'],'Downloaded',str(p.relative_to(root))
    except Exception as e: return d['id'],'Not downloaded: '+str(e)[:150],''
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex: results=list(ex.map(attempt,data))
byid={r[0]:r for r in results}
for d in data: d['pdf_status'],d['pdf_file']=byid[d['id']][1:]
(root/'datasets.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('PDFs downloaded:',sum(d['pdf_status']=='Downloaded' for d in data))
print('Records:',len(data))
