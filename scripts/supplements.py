"""Acquire primary supplement links extracted by references.py."""
import concurrent.futures,json
from acquire import ROOT,get
if __name__=='__main__':
    links=json.loads((ROOT/'data/supplement_links.json').read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: records=list(ex.map(get,[("supplements/"+u.split('/')[-1],u) for u in links]))
    (ROOT/'data/supplement_acquisition.json').write_text(json.dumps(records,indent=2))
    print([(r['file'],r['status']) for r in records])
