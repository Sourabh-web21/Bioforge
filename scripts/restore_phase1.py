"""Restore the acquired M1 sources, checking the original byte manifests."""

import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/phase1'
MANIFEST = ROOT / 'outputs/bioforge-datasets/phase1_acquisition.json'


def restore(entry):
    name = entry['file']
    destination = RAW / name
    if destination.is_file():
        body = destination.read_bytes()
        status = 'verified present'
    else:
        if name == 'Marionette/figshare_metadata.json':
            body = (ROOT / 'data/production_v1/publisher_metadata.json').read_bytes()
        else:
            url = entry.get('verified_pinned_url', entry['url'])
            request = urllib.request.Request(url, headers={'User-Agent': 'Bioforge-dataset-research/1.0'})
            with urllib.request.urlopen(request, timeout=40) as response:
                body = response.read(64_000_001)
        status = 'restored'
    if len(body) != entry['bytes'] or hashlib.sha256(body).hexdigest() != entry['sha256']:
        raise ValueError(f'Acquired source has changed: {name}. Preserve the original snapshot or record a new version.')
    if status == 'restored':
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(body)
    return name, status


def main():
    records = json.loads(MANIFEST.read_text(encoding='utf-8'))
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        for name, status in executor.map(restore, (r for r in records if r['status'] == 'downloaded')):
            print(name, status)


if __name__ == '__main__':
    main()
