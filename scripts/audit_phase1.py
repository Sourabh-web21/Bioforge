"""Audit the extended collection and freeze profile groups for the M1 benchmark.

This script counts and qualifies measured records. It does not train a model,
materialize target values in the split manifest, or score a held-out prediction.
"""

import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/phase1'
OUT = ROOT / 'data/production_v1'
ACQUISITION = ROOT / 'outputs/bioforge-datasets/phase1_acquisition.json'


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_frozen(name, value):
    path = OUT / name
    body = json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False) + '\n'
    if path.exists() and path.read_text(encoding='utf-8') != body:
        raise ValueError(f'Frozen audit output differs: {path}. Version any deliberate change.')
    path.write_text(body, encoding='utf-8')


def read_records(path, delimiter=','):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def valid_measurement(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0


def sheet_records(workbook, sheet):
    rows = iter(workbook[sheet].values)
    header = next(rows)
    return [dict(zip(header, row)) for row in rows if any(value is not None for value in row)]


# Terms are scoped to their source, and a repository software license alone
# does not establish permission for third-party data included in that repository.
SOURCE_DECISIONS = {
    'Marionette': ('selected for local noncommercial benchmark', 'CC BY-NC 4.0, publisher dataset version 1', 'https://doi.org/10.1021/acsomega.2c00483.s002'),
    'Oyetunde': ('exclude mirror from training; primary supplement is reference only', 'Article CC BY; populated third-party workbook provenance/reuse rights unconfirmed', 'https://doi.org/10.1371/journal.pone.0210558'),
    'ART': ('screening evidence only; exclude this version from fitting', 'Public tutorial data; exact data reuse terms unresolved, code has separate research license', 'https://github.com/JBEI/ART/blob/ef660900d0419274e161b48bf7d90b25a10d4577/README.md'),
    'NOMAD': ('screening evidence; method context only', 'Study repository; file-specific redistribution terms unresolved for these tables', 'https://doi.org/10.5281/zenodo.15721286'),
    'BiGG': ('candidate network structures/index, not measured labels', 'Repository model data terms permit research/noncommercial use; retain source notices and check model-specific terms', 'https://bigg.ucsd.edu/'),
    'yeast-GEM': ('candidate network structure', 'CC BY 4.0 at pinned release', 'https://github.com/SysBioChalmers/yeast-GEM/blob/v9.1.1/LICENSE.md'),
    'Yarrowia': ('candidate network structure', 'CC BY 4.0 at pinned revision', 'https://github.com/SysBioChalmers/Yarrowia_lipolytica_W29-GEM/blob/8e08e807cad59e265d751f0e2357f5af0ba30e67/LICENSE.md'),
    'NCBI': ('reference genome context; match assembly before use', 'Public RefSeq data; review accession-specific attribution and redistribution terms', 'https://www.ncbi.nlm.nih.gov/datasets/docs/v2/data-processing/policies-annotation/genomeftp/'),
    'ELISER': ('literature discovery index, not quantified outcome labels', 'Repository MIT; extracted article evidence and upstream rights still require review', 'https://github.com/emarquezz/ELISER-StrainDesignDB/blob/160ebdb308bcad525eab32f75963452c5551ef8c/LICENSE'),
    'LASER': ('parsed literature mirror; excluded from current benchmark', 'Mirror bundled with ELISER; underlying data rights and measured-row linkage unresolved', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC5779719/'),
    'ModelSEED': ('mapping context; preserve ambiguous identifiers', 'Mixed upstream database terms, including research-only resources; consult source-specific license', 'https://github.com/ModelSEED/ModelSEEDDatabase/blob/76aa70f9c370b2f016221c6e00bbbfc960c5dc2f/LICENSE'),
    'EMBL': ('catalogue of draft models; no measured labels', 'CC BY 4.0 at pinned revision', 'https://github.com/cdanielmachado/embl_gems/blob/260d0f133802adbc151de4d7b14fb34722e1d9f4/LICENSE.txt'),
    'MCF2Chem': ('unavailable; excluded from current benchmark', 'Public resource; file terms and content could not be checked', 'https://mcf.computbiol.com/downloads.html'),
    'PRIDE': ('unavailable; metadata request only', 'File terms and content unavailable', 'https://proteomecentral.proteomexchange.org/ui?pxid=PXD000498'),
}


def inventory():
    entries = load_json(ACQUISITION)
    checked = []
    downloaded = set()
    for entry in entries:
        name = entry['file']
        prefix = name.split('/')[0]
        use, license_status, terms = SOURCE_DECISIONS[prefix]
        record = dict(entry, use_decision=use, terms_status=license_status, terms_reference=terms)
        if entry['status'] == 'downloaded':
            path = RAW / name
            if name in downloaded or not path.is_file() or path.stat().st_size != entry['bytes'] or file_hash(path) != entry['sha256']:
                raise ValueError(f'Duplicate, missing or drifted source: {name}')
            downloaded.add(name)
            record['integrity'] = 'byte count and SHA-256 verified'
        else:
            record['use_decision'] = 'excluded from current task; failed acquisition recorded'
        checked.append(record)
    actual = {p.relative_to(RAW).as_posix() for p in RAW.rglob('*') if p.is_file()}
    if actual != downloaded:
        raise ValueError(f'Raw inventory mismatch: {sorted(actual ^ downloaded)}')
    return checked


def profile_candidates():
    mirror = openpyxl.load_workbook(RAW / 'Oyetunde/Oyetunde_et_al_data.xlsx', read_only=True, data_only=True)
    supplement = openpyxl.load_workbook(RAW / 'Oyetunde/S1.xlsx', read_only=True, data_only=True)
    rows = sheet_records(mirror, 'Data')
    usable = [r for r in rows if valid_measurement(r['titer'])]
    fields = ['paper_number', 'product_name', 'strain_background', 'reactor_type', 'media', 'temp', 'oxygen', 'cs1', 'cs_conc1', 'strain_background_genotype', 'genes_modified', 'titer', 'rate', 'yield', 'fermentation_time']
    missing = {f: sum(r[f] in (None, '', 'None', 'NA', 'N/A', 'nan') for r in rows) for f in fields}
    def titles(w):
        return {str(r[0]): str(r[2]).strip() for r in list(w['Papers'].values)[1:] if r[0] is not None and r[2] is not None}
    mirror_titles, paper_titles = titles(mirror), titles(supplement)
    matched_titles = sum(mirror_titles.get(key) == value for key, value in paper_titles.items())
    mirror.close()
    supplement.close()
    art = read_records(RAW / 'ART/Limonene_data_for_ART.csv')
    art_target = [r for r in art if r['Type'] == '4-isopropenyl-1-methyl-cyclohexene']
    valid_art = [r for r in art_target if r['24'] and valid_measurement(float(r['24']))]
    nomad = {}
    for path in sorted((RAW / 'NOMAD').glob('batch_experiments_*.csv')):
        data = read_records(path)
        strain_ids = [r['Strain'].strip() for r in data]
        nomad[path.name] = {'rows': len(data), 'strain_ids': sorted(set(strain_ids)), 'rows_missing_any_column': sum(any(v is None or v.strip() == '' for v in r.values()) for r in data), 'columns': list(data[0])}
    eliser = read_records(RAW / 'ELISER/ELISER_DB_v3.csv', delimiter=';')
    laser = load_json(RAW / 'LASER/parsed_LASER_DB.json')
    laser_projects = [project for year in laser.values() for bucket in year.values() for project in bucket.values()]
    laser_designs = [record for project in laser_projects for name, record in project.items() if name.startswith('Mutant') and isinstance(record, dict)]
    def laser_field(record, field):
        value = record.get(field)
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return value
    def laser_numeric(record, field):
        try:
            return valid_measurement(float(laser_field(record, field)))
        except (ValueError, TypeError):
            return False
    return {
        'Oyetunde': {'rows': len(rows), 'finite_nonnegative_titer_rows': len(usable), 'paper_ids_all': len({r['paper_number'] for r in rows}), 'paper_ids_with_titer': len({r['paper_number'] for r in usable}), 'products_with_titer': len({r['product_name'] for r in usable}), 'exact_duplicate_rows': len(rows) - len({str(r) for r in rows}), 'missing_by_field': missing, 'publisher_title_ids': len(paper_titles), 'mirror_title_ids': len(mirror_titles), 'matching_title_ids': matched_titles, 'independent_eligible_training_groups': 0, 'decision': 'Reject for v1. Paper-title concordance supports lineage of the mirror but cannot establish its measured cell-level values or measurement-versus-estimate status. Original workbook access returned 403. Revisit with original source or audited primary measurements.'},
        'ART': {'rows': len(art), 'target_rows': len(art_target), 'valid_target_rows': len(valid_art), 'unique_line_ids': len({r['Line Name'] for r in art_target}), 'study_ids': len({r['Study ID'] for r in art}), 'target_units': sorted({r['Y Units'] for r in art_target}), 'missing_strain_field_rows': sum(r['Strain(s)'] == '' for r in art), 'duplicate_target_line_ids': len(art_target) - len({r['Line Name'] for r in art_target}), 'decision': 'Retain as comparison lead: small DH1 study; line-level titer at 24h; protein abundances and OD are post-treatment; separate reuse terms and precise pre-treatment condition codes not resolved.'},
        'NOMAD': {'files': nomad, 'decision': 'Retain as model and experiment context. Published time-series summaries of 11 named yeast strains. Measurement times and repeated design observations are dependent; the source tables alone cannot supply enough independent endpoint design labels for a three-way benchmark.'},
        'ELISER': {'rows': len(eliser), 'distinct_pmid': len({r['PMID'] for r in eliser if r['PMID']}), 'missing_by_field': {f:sum(not r.get(f) for r in eliser) for f in eliser[0]}, 'decision': 'Literature index only in v1, no quantitative production column.'},
        'LASER': {'top_level_year_keys': sorted(laser), 'project_records': len(laser_projects), 'distinct_raw_doi_strings': len({str(p['DOI']).strip() for p in laser_projects if p.get('DOI')}), 'design_dictionaries': len(laser_designs), 'numeric_nonnegative_final_titer_fields': sum(laser_numeric(r, 'FinalTiter') for r in laser_designs), 'numeric_nonnegative_final_yield_fields': sum(laser_numeric(r, 'FinalYield') for r in laser_designs), 'numeric_titer_with_mass_concentration_label': sum(laser_numeric(r, 'FinalTiter') and laser_field(r, 'TiterUnits') in ('g/L', 'mg/L') for r in laser_designs), 'decision': 'Parsed source mirror. These aggregate field counts do not establish independent measured outcomes, unit comparability or reuse rights. Exclude from v1.'},
        'MCF2Chem': {'decision': 'Exclude due to failed bulk data access (HTTP 502, legacy 404), recorded previous and current attempt. Candidate for future expansion.'},
    }


def audit_selected(protocol):
    path = RAW / protocol['source_file']
    metadata = load_json(RAW / 'Marionette/figshare_metadata.json')
    publisher_file = metadata['files'][0]
    if (file_hash(path) != protocol['source_sha256'] or hashlib.md5(path.read_bytes()).hexdigest() != protocol['publisher_md5']
            or metadata['doi'] != protocol['dataset_doi'] or metadata['version'] != protocol['publisher_dataset_version']
            or publisher_file['id'] != protocol['publisher_file_id'] or publisher_file['computed_md5'] != protocol['publisher_md5']
            or metadata['license']['name'] != 'CC BY-NC 4.0'):
        raise ValueError('Selected publisher source differs from the frozen protocol')
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = iter(workbook[protocol['sheet']].values)
    header = next(rows)
    if list(header[:5]) != protocol['features'] + [protocol['target_column']]:
        raise ValueError('Unexpected workbook columns')
    groups = defaultdict(list)
    decisions = []
    controls = 0
    allowed = [(2, 10, 50), (50, 200, 500), (2, 5, 20), (25, 100, 200)]
    for row_number, row in enumerate(rows, 2):
        profile = row[:4]
        measurement = row[4]
        if profile[:3] == (None, None, None) and profile[3] == 100 and valid_measurement(measurement):
            controls += 1
            decisions.append({'source_row': row_number, 'design_id': None, 'decision': 'positive-control construct excluded'})
            continue
        if not all(value in levels for value, levels in zip(profile, allowed)):
            raise ValueError(f'Unexpected profile at workbook row {row_number}')
        if measurement is not None and not valid_measurement(measurement):
            raise ValueError(f'Invalid measured titer at workbook row {row_number}')
        groups[profile].append(row_number)
        decisions.append({'source_row': row_number, 'profile': list(profile), 'decision': 'eligible' if measurement is not None else 'missing observation, excluded'})
    workbook.close()
    seed = protocol['split']['seed']
    valid_counts = Counter(tuple(r['profile']) for r in decisions if r['decision'] == 'eligible')
    if set(groups) != set(product(*allowed)) or set(groups) != set(valid_counts) or min(valid_counts.values()) < 2:
        raise ValueError('Unexpected profile completeness')
    ordered = sorted(groups, key=lambda profile: hashlib.sha256(json.dumps([seed, *profile], separators=(',', ':')).encode()).hexdigest())
    n_dev = protocol['split']['development_groups']
    n_cal = protocol['split']['calibration_groups']
    n_final = protocol['split']['final_test_groups']
    if n_dev + n_cal + n_final != len(ordered):
        raise ValueError('Protocol split counts must cover every profile')
    manifest = []
    for index, profile in enumerate(ordered):
        design_id = 'MVA-' + '-'.join(map(str, profile))
        split = 'development' if index < n_dev else 'calibration' if index < n_dev + n_cal else 'final_test'
        manifest.append({'design_id': design_id, 'features': dict(zip(protocol['features'], profile)), 'split': split, 'source_rows': groups[profile], 'eligible_observations': valid_counts[profile]})
    lookup = {tuple(g['features'].values()): g for g in manifest}
    for decision in decisions:
        if 'profile' in decision:
            profile = tuple(decision.pop('profile'))
            decision['design_id'] = lookup[profile]['design_id']
            decision['split'] = lookup[profile]['split']
    assignments = {s: [g for g in manifest if g['split'] == s] for s in ('development', 'calibration', 'final_test')}
    if len({r for g in manifest for r in g['source_rows']}) != sum(len(g['source_rows']) for g in manifest):
        raise ValueError('Duplicate source row across design groups')
    for index, name in enumerate(protocol['features']):
        if {g['features'][name] for g in assignments['development']} != set(allowed[index]):
            raise ValueError(f'Development set does not cover feature levels: {name}')
    summary = {'source_rows': len(decisions), 'control_rows_excluded': controls, 'complete_profile_rows': sum(map(len, groups.values())), 'eligible_measured_observations': sum(valid_counts.values()), 'missing_observations_excluded': sum(map(len, groups.values())) - sum(valid_counts.values()), 'distinct_profiles': len(groups), 'study_count': 1, 'independent_study_holdout': False, 'measured_observations_per_profile': dict(sorted(Counter(valid_counts.values()).items())), 'groups_by_split': {s: len(g) for s, g in assignments.items()}, 'observations_by_split': {s: sum(r['eligible_observations'] for r in g) for s, g in assignments.items()}, 'development_covers_every_input_level': True, 'source_integrity': 'SHA-256 plus publisher MD5 and dataset DOI/version verified', 'batch_or_day_groups': 'Unavailable; repeated observations and shared experimental conditions may be correlated. Within-study design-group protocol only.', 'label_access': 'M1 inspected public workbook for row validity and aggregate quality; no new fit, prediction or final scoring.'}
    return summary, manifest, decisions


def main():
    protocol = load_json(OUT / 'protocol.json')
    checked = inventory()
    candidates = profile_candidates()
    summary, groups, decisions = audit_selected(protocol)
    write_frozen('source_inventory.json', checked)
    write_frozen('split_manifest.json', {'benchmark_id': protocol['benchmark_id'], 'source_sha256': protocol['source_sha256'], 'protocol_sha256': file_hash(OUT / 'protocol.json'), 'groups': groups})
    write_frozen('row_decisions.json', {'benchmark_id': protocol['benchmark_id'], 'rows': decisions})
    write_frozen('audit.json', {'benchmark_id': protocol['benchmark_id'], 'inventory': {'downloaded': sum(r['status'] == 'downloaded' for r in checked), 'unsuccessful_requests': sum(r['status'] != 'downloaded' for r in checked), 'bytes': sum(r.get('bytes', 0) for r in checked)}, 'candidate_profiles': candidates, 'selected': summary})
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
