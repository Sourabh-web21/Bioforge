"""Stable paths, frozen versioned metadata and checksummed source access."""

import json
from pathlib import Path

from bioforge.common import ROOT, DATA, sha

VERSION = 'foundation_v1'
METADATA = DATA / VERSION
PROTOCOL = DATA / 'production_v1'
RAW = DATA / 'raw' / 'phase1'
DERIVED = DATA / 'raw' / 'derived' / VERSION


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False, sort_keys=False) + '\n').encode('utf-8')


def write_frozen(path, value):
    path = Path(path)
    body = json_bytes(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open('xb') as handle:
            handle.write(body)
    except FileExistsError:
        if path.read_bytes() != body:
            raise ValueError(f'Frozen foundation artifact differs: {path}. Version deliberate changes.')


def checked_source(relative_path):
    """Verify an acquired source or archived artifact before use."""
    path = (ROOT / relative_path).resolve()
    if not path.is_relative_to(ROOT.resolve()):
        raise ValueError('Source path must be inside the repository')
    if path.is_relative_to(RAW.resolve()):
        name = path.relative_to(RAW.resolve()).as_posix()
        records = [item for item in read_json(PROTOCOL / 'source_inventory.json')
                   if item['file'] == name and item['status'] == 'downloaded']
        if len(records) != 1:
            raise ValueError(f'Source is absent or ambiguous in M1 inventory: {name}')
        record = records[0]
        expected = record['sha256']
        if not path.is_file() or path.stat().st_size != record['bytes']:
            raise ValueError(f'Source file is missing or has changed size: {name}')
    else:
        name = path.relative_to(ROOT.resolve()).as_posix()
        expected = read_json(ROOT / 'results' / 'artifact_manifest.json').get(name)
        if not expected:
            raise ValueError(f'Unregistered archived artifact: {name}')
    if sha(path) != expected:
        raise ValueError(f'Source checksum mismatch: {relative_path}')
    return path, expected
