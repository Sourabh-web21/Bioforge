"""Ingest the frozen production study and expose split-safe model inputs."""

import csv
import hashlib
import json
import math
import os
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
import pandas as pd

from bioforge.common import sha
from .registry import get_entry
from .schema import ExperimentRecord, Outcome, Provenance, Quantity, StudyContext
from .storage import DERIVED, METADATA, PROTOCOL, checked_source, json_bytes, read_json, write_frozen

BENCHMARK = 'ecoli_marionette_limonene_v1'
FEATURES = ('Ara', 'Cho', 'Cuma', 'IPTG')
SPLITS = ('development', 'calibration', 'final_test')
TARGET = 'target_mg_L'
MANIFEST = METADATA / 'ingestion_manifest.json'
CONTEXT = METADATA / 'study_context.json'
SCHEMA = METADATA / 'experiment_record.schema.json'


def expected_design_id(profile):
    return 'MVA-' + '-'.join(str(v) for v in profile)


def verify_frozen_groups(protocol, split_manifest, row_manifest):
    if protocol['benchmark_id'] != BENCHMARK or tuple(protocol['features']) != FEATURES:
        raise ValueError('Unexpected benchmark or feature allowlist')
    if (split_manifest['benchmark_id'] != BENCHMARK or row_manifest['benchmark_id'] != BENCHMARK
            or split_manifest['protocol_sha256'] != sha(PROTOCOL / 'protocol.json')
            or split_manifest['source_sha256'] != protocol['source_sha256']):
        raise ValueError('M1 benchmark manifests disagree')
    groups = {}
    row_group = {}
    for group in split_manifest['groups']:
        profile = tuple(group['features'].get(name) for name in FEATURES)
        if tuple(group['features']) != FEATURES or any(type(value) is not int for value in profile):
            raise ValueError('Malformed M1 design features')
        design_id = group['design_id']
        if design_id != expected_design_id(profile) or design_id in groups or group['split'] not in SPLITS:
            raise ValueError('Duplicate or invalid design ID or split')
        groups[design_id] = group
        for row in group['source_rows']:
            if type(row) is not int or row <= 1 or row in row_group:
                raise ValueError('Duplicate or invalid design source row')
            row_group[row] = group
    seed = protocol['split']['seed']
    ordered = sorted(groups.values(), key=lambda g: hashlib.sha256(json.dumps([seed, *g['features'].values()], separators=(',', ':')).encode()).hexdigest())
    counts = [protocol['split'][f'{split}_groups'] for split in SPLITS]
    assignments = [split for split, count in zip(SPLITS, counts) for _ in range(count)]
    if len(ordered) != len(assignments) or [g['split'] for g in ordered] != assignments:
        raise ValueError('Frozen group assignments do not reproduce from the preregistered seed')
    if [group['design_id'] for group in ordered] != [group['design_id'] for group in split_manifest['groups']]:
        raise ValueError('Frozen manifest design ordering has changed')
    decisions = {}
    eligible = Counter()
    for decision in row_manifest['rows']:
        row = decision['source_row']
        if type(row) is not int or row <= 1 or row in decisions:
            raise ValueError('Duplicate or invalid row decision')
        decisions[row] = decision
        group = row_group.get(row)
        if group is None:
            if decision['decision'] != 'positive-control construct excluded' or decision['design_id'] is not None or 'split' in decision:
                raise ValueError('Non-design row is not an excluded control')
        else:
            if (decision['design_id'] != group['design_id'] or decision['split'] != group['split']
                    or decision['decision'] not in ('eligible', 'missing observation, excluded')):
                raise ValueError('Row decision conflicts with design assignment')
            if decision['decision'] == 'eligible':
                eligible[group['design_id']] += 1
    if not set(row_group).issubset(decisions):
        raise ValueError('Some manifest rows have no eligibility decision')
    if any(eligible[k] != v['eligible_observations'] or eligible[k] < 2 for k, v in groups.items()):
        raise ValueError('Eligible observation count differs from the frozen manifest')
    return groups, row_group, decisions


def _record(row, group, observation, protocol, context):
    design_id = group['design_id']
    return ExperimentRecord(
        record_id=f'{BENCHMARK}:TableS2:{row}', benchmark_id=BENCHMARK, context=context,
        design_id=design_id, observation_id=f'TableS2:{row}', biological_replicate_id=None, batch_id=None,
        split=group['split'], inputs={name: Quantity.from_original(group['features'][name], 'micromolar') for name in FEATURES},
        outcome=Outcome(outcome_type='assay_concentration', measurement_kind='measured',
                        quantity=Quantity.from_original(observation, 'mg/L'),
                        measurement_time=Quantity.from_original(48, 'h'), time_basis='after induction',
                        measurement_basis=protocol['target_units']),
        provenance=Provenance(source_file=protocol['source_file'], source_sha256=protocol['source_sha256'],
                              source_sheet=protocol['sheet'], source_row=row, source_doi=protocol['dataset_doi'],
                              source_version=protocol['publisher_dataset_version']))


def _check_context(context, protocol):
    if (context.paper_doi != protocol['paper_doi'] or context.dataset_doi != protocol['dataset_doi']
            or context.organism.assembly_accession is not None):
        raise ValueError('Study context differs from the frozen protocol or claims an engineered assembly')
    if (protocol['feature_units'] != 'micromolar, as specified by the paper for the induction profiles'
            or not protocol['target_units'].startswith('mg/L, as reported by the source assay;')):
        raise ValueError('Study units differ from the supported frozen protocol')
    reference = get_entry('iML1515')
    if (reference['benchmark_id'] != protocol['benchmark_id']
            or context.organism.parent_reference_assembly != reference['organism']['assembly_accession']
            or context.organism.parent_reference_taxon_id != reference['organism']['taxon_id']):
        raise ValueError('Study parent reference differs from the model registry')


def validate_source(protocol, split_manifest, row_manifest, context):
    """Validate all rows for eligibility, yielding observations before partition export.

    Public final-test source values are inspected solely to verify M1 eligibility.
    They are never aggregated or returned as a training-ready table during ingestion.
    """
    groups, row_group, decisions = verify_frozen_groups(protocol, split_manifest, row_manifest)
    _check_context(context, protocol)
    path, checksum = checked_source(f'data/raw/phase1/{protocol["source_file"]}')
    if checksum != protocol['source_sha256'] or hashlib.md5(path.read_bytes()).hexdigest() != protocol['publisher_md5']:
        raise ValueError('Publisher workbook no longer matches the frozen source')
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        iterator = iter(workbook[protocol['sheet']].values)
        if tuple(next(iterator)[:5]) != (*FEATURES, protocol['target_column']):
            raise ValueError('Unexpected source columns')
        seen = set()
        counts = Counter()
        available = defaultdict(list)
        for row, values in enumerate(iterator, 2):
            if row not in decisions:
                raise ValueError(f'Unexpected workbook row: {row}')
            seen.add(row)
            decision = decisions[row]['decision']
            group = row_group.get(row)
            measured = values[4]
            if group is None:
                if values[:4] != (None, None, None, 100) or not _valid_titer(measured):
                    raise ValueError(f'Control row differs from audited source: {row}')
                counts['control_rows_excluded'] += 1
                continue
            if values[:4] != tuple(group['features'][name] for name in FEATURES):
                raise ValueError(f'Source inputs differ from frozen profile: {row}')
            if decision == 'missing observation, excluded':
                if measured is not None:
                    raise ValueError(f'Missing observation changed: {row}')
                counts['missing_observations_excluded'] += 1
                continue
            if not _valid_titer(measured):
                raise ValueError(f'Invalid source measurement: {row}')
            record = _record(row, group, measured, protocol, context)
            counts[group['split']] += 1
            # Do not export or aggregate held-out targets in the preparation path.
            if group['split'] != 'final_test':
                available[group['design_id']].append(record)
        if seen != set(decisions):
            raise ValueError('Workbook rows differ from frozen eligibility decisions')
    finally:
        workbook.close()
    expected = read_json(PROTOCOL / 'audit.json')['selected']
    if ({s: counts[s] for s in SPLITS} != expected['observations_by_split']
            or counts['control_rows_excluded'] != expected['control_rows_excluded']
            or counts['missing_observations_excluded'] != expected['missing_observations_excluded']):
        raise ValueError('Validated counts differ from M1 audit')
    return groups, available, dict(counts)


def _valid_titer(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0


def _write_csv(path, fieldnames, rows):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def build_dataset():
    protocol = read_json(PROTOCOL / 'protocol.json')
    split_manifest = read_json(PROTOCOL / 'split_manifest.json')
    context = StudyContext.model_validate_json(CONTEXT.read_text(encoding='utf-8'))
    groups, available, counts = validate_source(protocol, split_manifest, read_json(PROTOCOL / 'row_decisions.json'), context)
    write_frozen(SCHEMA, ExperimentRecord.model_json_schema())
    destination = DERIVED / BENCHMARK
    DERIVED.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='ingestion-', dir=DERIVED) as temporary:
        stage = Path(temporary) / BENCHMARK
        stage.mkdir()
        summaries = {}
        for split in SPLITS:
            selected = [g for g in groups.values() if g['split'] == split]
            features = [{'design_id': g['design_id'], **g['features']} for g in selected]
            _write_csv(stage / f'{split}_features.csv', ['design_id', *FEATURES], features)
            summaries[split] = {'design_groups': len(selected), 'validated_observations': counts[split],
                                'label_access': 'withheld for later controlled scorer' if split == 'final_test' else 'available'}
            if split == 'final_test':
                continue
            labels = []
            with (stage / f'{split}_records.jsonl').open('w', encoding='utf-8', newline='\n') as handle:
                for group in selected:
                    records = available[group['design_id']]
                    if len(records) != group['eligible_observations']:
                        raise ValueError(f'Observation count differs for {group["design_id"]}')
                    mean = math.fsum(record.outcome.quantity.standardized_value for record in records) / len(records)
                    labels.append({'design_id': group['design_id'], TARGET: mean})
                    for record in records:
                        handle.write(record.model_dump_json() + '\n')
            _write_csv(stage / f'{split}_labels.csv', ['design_id', TARGET], labels)
        files = {p.name: {'sha256': sha(p), 'bytes': p.stat().st_size} for p in sorted(stage.iterdir())}
        metadata_hashes = {p.name: sha(p) for p in [CONTEXT, SCHEMA, METADATA / 'registry.json', METADATA / 'identifier_mappings.json']}
        m1_hashes = {name: sha(PROTOCOL / name) for name in ['protocol.json', 'split_manifest.json', 'row_decisions.json', 'audit.json', 'source_inventory.json']}
        manifest = {'schema_version': 1, 'benchmark_id': BENCHMARK, 'source_sha256': protocol['source_sha256'],
                    'm1_artifact_hashes': m1_hashes, 'foundation_metadata_hashes': metadata_hashes,
                    'feature_columns': list(FEATURES), 'target_column': TARGET, 'target_unit': 'mg/L',
                    'splits': summaries, 'control_rows_excluded': counts['control_rows_excluded'],
                    'missing_observations_excluded': counts['missing_observations_excluded'],
                    'group_disjointness_verified': True, 'final_test_targets_materialized': False,
                    'label_access_policy': 'M1 and M2 public workbook eligibility inspection only; final labels are reserved for a later controlled M4 scorer after freezing checkpoints/calibration and predictions.',
                    'derived_files': files}
        if MANIFEST.exists() and read_json(MANIFEST) != manifest:
            raise ValueError('Ingestion manifest would change. Create a new version for deliberate changes.')
        if not destination.exists():
            try:
                os.rename(stage, destination)
            except OSError:
                # Another concurrent run may have published the same files.
                if not destination.is_dir():
                    raise
        verify_files(destination, manifest)
        write_frozen(MANIFEST, manifest)
    return manifest


def verify_files(directory, manifest):
    expected = manifest['derived_files']
    if not directory.is_dir() or {p.name for p in directory.iterdir()} != set(expected):
        raise ValueError(f'Derived directory contents differ from manifest: {directory}')
    for name, record in expected.items():
        path = directory / name
        if not path.is_file() or path.stat().st_size != record['bytes'] or sha(path) != record['sha256']:
            raise ValueError(f'Derived artifact checksum mismatch: {name}')


def load_partition(split, include_labels=False):
    """Read a verified partition using the frozen feature allowlist."""
    if split not in SPLITS or type(include_labels) is not bool:
        raise ValueError('Unknown split or invalid label request')
    if split == 'final_test' and include_labels:
        raise PermissionError('Final labels are reserved for controlled scoring; use feature-only evaluation')
    manifest = read_json(MANIFEST)
    if manifest['benchmark_id'] != BENCHMARK or manifest['feature_columns'] != list(FEATURES) or manifest['target_column'] != TARGET or manifest['final_test_targets_materialized']:
        raise ValueError('Unexpected ingestion manifest')
    for name, digest in manifest['m1_artifact_hashes'].items():
        if sha(PROTOCOL / name) != digest:
            raise ValueError(f'M1 source manifest changed: {name}')
    for name, digest in manifest['foundation_metadata_hashes'].items():
        if sha(METADATA / name) != digest:
            raise ValueError(f'Foundation metadata changed: {name}')
    directory = DERIVED / BENCHMARK
    verify_files(directory, manifest)
    frame = pd.read_csv(directory / f'{split}_features.csv', dtype={'design_id': str})
    if list(frame.columns) != ['design_id', *FEATURES] or frame['design_id'].duplicated().any() or frame.isna().any().any():
        raise ValueError('Partition includes invalid columns or design records')
    group_manifest = read_json(PROTOCOL / 'split_manifest.json')['groups']
    expected = [{'design_id': g['design_id'], **g['features']} for g in group_manifest if g['split'] == split]
    if frame.to_dict(orient='records') != expected:
        raise ValueError('Partition rows differ from the M1 design split')
    if include_labels:
        labels = pd.read_csv(directory / f'{split}_labels.csv', dtype={'design_id': str})
        if list(labels.columns) != ['design_id', TARGET] or not all(_valid_titer(v) for v in labels[TARGET]) or list(labels['design_id']) != list(frame['design_id']):
            raise ValueError('Invalid partition labels')
        frame = frame.merge(labels, on='design_id', validate='one_to_one')
    return frame
