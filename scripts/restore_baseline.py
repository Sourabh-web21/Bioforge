"""Restore archived numerical inputs without rewriting their acquisition ledgers."""

import concurrent.futures
import datetime
import hashlib
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
RAW = DATA / 'raw'
RECOVERY = DATA / 'baseline_document_recovery.json'


def sha(body):
    return hashlib.sha256(body).hexdigest()


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Bioforge-research/0.1'})
    with urllib.request.urlopen(request, timeout=40) as response:
        body = response.read(20_000_001)
    if len(body) > 20_000_000:
        raise ValueError(f'File exceeds archival download bound: {url}')
    return body


def restore_document(entry):
    original = RAW / entry['file']
    if original.is_file():
        if sha(original.read_bytes()) != entry['sha256']:
            raise ValueError('Existing original publisher document checksum mismatch')
        return 'original documentary input verified'
    alternative = RAW / 'recovered/yeast_article.html'
    record = json.loads(RECOVERY.read_text(encoding='utf-8')) if RECOVERY.is_file() else None
    if alternative.is_file():
        if not record or record['original_sha256'] != entry['sha256'] or sha(alternative.read_bytes()) != record['recovered_sha256']:
            raise ValueError('Existing recovered document checksum mismatch')
        return 'alternate documentary input verified'
    try:
        body = fetch(entry['url'])
    except Exception:
        body = b''
    if sha(body) == entry['sha256']:
        original.parent.mkdir(parents=True, exist_ok=True)
        original.write_bytes(body)
        return 'original documentary input restored'
    url = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC7519671/'
    body = fetch(url)
    if len(body) < 10_000 or b'10.1038/s41467-020-17910-1' not in body:
        raise ValueError('Alternate primary paper failed DOI/content verification')
    alternative.parent.mkdir(parents=True, exist_ok=True)
    alternative.write_bytes(body)
    new_record = {'file': entry['file'], 'original_source': entry['url'], 'original_sha256': entry['sha256'], 'recovered_source': url, 'recovered_file': 'recovered/yeast_article.html', 'recovered_sha256': sha(body), 'bytes': len(body), 'retrieved_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'status': 'original publisher HTML unavailable; alternate primary text for same DOI verified', 'role': 'primary paper documentary evidence, not a numerical training or simulation input'}
    if record:
        new_record['previous_recovery_records'] = record.get('previous_recovery_records', []) + [{k: v for k, v in record.items() if k != 'previous_recovery_records'}]
    RECOVERY.write_text(json.dumps(new_record, indent=2) + '\n', encoding='utf-8')
    return 'alternate documentary input recovered and recorded'


def restore(entry):
    name = entry['file']
    if name == 'yeast_article.html':
        return name, restore_document(entry)
    path = RAW / name
    if path.is_file():
        if sha(path.read_bytes()) != entry['sha256']:
            raise ValueError(f'Existing archival input checksum mismatch: {name}')
        return name, 'verified present'
    body = fetch(entry['url'])
    if sha(body) != entry['sha256']:
        raise ValueError(f'Historical input checksum mismatch: {name}')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    return name, 'restored verified'


def main():
    entries = []
    for manifest in ['acquisition.json', 'supplement_acquisition.json']:
        entries.extend(r for r in json.loads((DATA / manifest).read_text(encoding='utf-8')) if r['status'] == 'downloaded')
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        for name, status in executor.map(restore, entries):
            print(name, status)


if __name__ == '__main__':
    main()
