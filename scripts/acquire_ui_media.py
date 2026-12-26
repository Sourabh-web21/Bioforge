"""Acquire reusable microscopy references with verified attribution and checksums."""
import datetime,hashlib,json,pathlib,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
DEST=ROOT/'bioforge_ui/static/media'
SOURCES=[
 dict(file='yeast-sem.jpg',url='https://upload.wikimedia.org/wikipedia/commons/9/95/Saccharomyces_cerevisiae_SEM.jpg',source='https://commons.wikimedia.org/wiki/File:Saccharomyces_cerevisiae_SEM.jpg',title='Saccharomyces cerevisiae SEM',author='Mogana Das Murtey and Patchamuthu Ramasamy',license='CC BY 3.0',license_url='https://creativecommons.org/licenses/by/3.0/',year=2016),
 dict(file='yeast-microscopy.jpg',url='https://wwwn.cdc.gov/phil/PHIL_Images/16299/16299_lores.jpg',source='https://wwwn.cdc.gov/PHIL/Details.aspx?pid=16299',title='Saccharomyces cerevisiae photomicrograph, 900X, PHIL 16299',author='CDC / Dr. Hardin',license='Public domain, with CDC source attribution',license_url='https://wwwn.cdc.gov/PHIL/Details.aspx?pid=16299',year=1965),
 dict(file='ecoli-sem.jpg',url='https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3a/E._coli_Bacteria_%287316101966%29.jpg/1280px-E._coli_Bacteria_%287316101966%29.jpg',source='https://commons.wikimedia.org/wiki/File:EscherichiaColi_NIAID.jpg',title='Escherichia coli bacteria, scanning electron micrograph',author='NIAID',license='Public domain',license_url='https://commons.wikimedia.org/wiki/File:EscherichiaColi_NIAID.jpg',year=2002,modification='Acquired as the 1280 px wide rescaled version published by the source, not the full-resolution original. CSS cropping and contextual labels applied in the interface.'),
]
if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    for record in SOURCES:
        p=DEST/record['file']
        if not p.exists():
            req=urllib.request.Request(record['url'],headers={'User-Agent':'BioforgeResearch/0.1 (licensed educational image acquisition)'})
            with urllib.request.urlopen(req,timeout=30) as r:body=r.read(3_000_001)
            if len(body)>3_000_000 or not body.startswith(b'\xff\xd8'):raise ValueError('Expected a JPEG under 3 MB')
            p.write_bytes(body)
        record.update(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size,retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),role='Species reference only; not a photograph of the experimental clone, a model output, or validation evidence.')
        record.setdefault('modification','Original source bytes preserved. CSS cropping, gradients and contextual labels applied in the interface.')
    (DEST/'credits.json').write_text(json.dumps(SOURCES,indent=2))
    print([(r['file'],r['bytes'],r['license']) for r in SOURCES])
