import hashlib
import json
from pathlib import Path

import pytest

from bioforge import audit


def test_document_recovery_never_waives_numerical_input_hash(tmp_path, monkeypatch):
    monkeypatch.setattr(audit, 'DATA', tmp_path)
    raw = tmp_path / 'raw'
    recovered = raw / 'recovered/yeast_article.html'
    recovered.parent.mkdir(parents=True)
    numerical = raw / 'observations.csv'
    numerical.write_bytes(b'original numerical observations')
    recovered.write_bytes(b'alternate primary document')
    original_hash = hashlib.sha256(b'original webpage').hexdigest()
    source = 'https://example.com/original'
    (tmp_path / 'acquisition.json').write_text(json.dumps([
        {'file': 'observations.csv', 'status': 'downloaded', 'sha256': hashlib.sha256(numerical.read_bytes()).hexdigest()},
        {'file': 'yeast_article.html', 'status': 'downloaded', 'sha256': original_hash, 'url': source},
    ]), encoding='utf-8')
    (tmp_path / 'baseline_document_recovery.json').write_text(json.dumps({
        'file': 'yeast_article.html', 'original_sha256': original_hash, 'original_source': source,
        'recovered_file': 'recovered/yeast_article.html', 'recovered_sha256': hashlib.sha256(recovered.read_bytes()).hexdigest(),
    }), encoding='utf-8')
    audit.verify_raw()
    numerical.write_bytes(b'changed numerical observations')
    with pytest.raises(ValueError, match='observations.csv'):
        audit.verify_raw()
    numerical.write_bytes(b'original numerical observations')
    recovered.write_bytes(b'changed documentary evidence')
    with pytest.raises(ValueError, match='yeast_article.html'):
        audit.verify_raw()


def test_frozen_production_manifest_scope_and_no_overlap():
    path = Path(__file__).resolve().parents[1] / 'data/production_v1'
    protocol_bytes = (path / 'protocol.json').read_bytes()
    protocol = json.loads(protocol_bytes)
    manifest = json.loads((path / 'split_manifest.json').read_text(encoding='utf-8'))
    row_audit = json.loads((path / 'row_decisions.json').read_text(encoding='utf-8'))
    summary = json.loads((path / 'audit.json').read_text(encoding='utf-8'))['selected']
    assert manifest['protocol_sha256'] == hashlib.sha256(protocol_bytes).hexdigest()
    groups = manifest['groups']
    assert len(groups) == len({g['design_id'] for g in groups}) == 81
    assert len({tuple(g['features'].values()) for g in groups}) == 81
    assert all(list(g['features']) == protocol['features'] for g in groups)
    row_to_group = {r: g for g in groups for r in g['source_rows']}
    assert len(row_to_group) == sum(len(g['source_rows']) for g in groups) == 648
    counts = {s: sum(g['split'] == s for g in groups) for s in ('development', 'calibration', 'final_test')}
    assert counts == summary['groups_by_split'] == {'development': 57, 'calibration': 12, 'final_test': 12}
    eligible_rows = [r for r in row_audit['rows'] if r['decision'] == 'eligible']
    assert len(eligible_rows) == sum(g['eligible_observations'] for g in groups) == 540
    for row in row_audit['rows']:
        assert 'target' not in row
        if row['source_row'] in row_to_group:
            g = row_to_group[row['source_row']]
            assert row['design_id'] == g['design_id'] and row['split'] == g['split']
