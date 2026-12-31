"""Audit alternative primary datasets without combining incompatible cultures."""

import argparse
import hashlib
import io
import math
import os
from pathlib import Path
import tempfile
from zipfile import ZipFile

import numpy as np
import openpyxl
import pandas as pd

from bioforge.common import ROOT, now, sha
from bioforge.foundation.storage import json_bytes, read_json

RAW = ROOT / 'data/raw/m3_alternatives_v1'
META = ROOT / 'data/m3_alternatives_v1'


def sheet(archive, name):
    workbook = openpyxl.load_workbook(io.BytesIO(archive.read(name)), read_only=True, data_only=True)
    try:
        if len(workbook.sheetnames) != 1:
            raise ValueError('Review unexpected additional worksheets')
        return list(workbook.active.values)
    finally:
        workbook.close()


def join_unique(left, right, *, key):
    if left[key].duplicated().any() or right[key].duplicated().any():
        raise ValueError('Ambiguous culture IDs; refuse a many-to-many join')
    if set(left[key]) != set(right[key]):
        raise ValueError('Culture coverage differs across assays')
    return left.merge(right, on=key, validate='one_to_one')


def inspect(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Use a new versioned alternative-data output directory')
    sources = read_json(META / 'sources.json')
    for record in sources['files']:
        path = ROOT / record['path']
        if sha(path) != record['sha256'] or path.stat().st_size != record['bytes']:
            raise ValueError(f'Changed source: {path.name}')
        if 'publisher_md5' in record and hashlib.md5(path.read_bytes()).hexdigest() != record['publisher_md5']:
            raise ValueError('Publisher MD5 differs')
    with ZipFile(RAW / 'sb7b00204_si_002.zip') as archive:
        gcms = pd.read_csv(io.BytesIO(archive.read('PCAP_GCMS.csv')))
        gcms = gcms[['Line Name', '24']].rename(columns={'24': 'limonene_source_value_24h'})
        rows = sheet(archive, 'PCAP_OD.xlsx')
        od = pd.DataFrame(rows[1:], columns=rows[0])[['Line Name', 24]].rename(columns={24: 'OD600_24h'})
        protein = pd.read_csv(io.BytesIO(archive.read('PCAP_Proteomics.csv'))).rename(columns={'Unnamed: 0': 'Line Name'})
        protein_columns = list(protein.columns[1:])
        rows = sheet(archive, 'PCAP_Experiment_Description.xlsx')
        description = pd.DataFrame(rows[1:], columns=rows[0])
        matched = join_unique(join_unique(join_unique(gcms, od, key='Line Name'), protein, key='Line Name'), description, key='Line Name')
        if len(matched) != 30 or len(protein_columns) != 9:
            raise ValueError('Unexpected PCAP culture/protein counts')
        if not np.isfinite(matched[['limonene_source_value_24h', 'OD600_24h', *protein_columns]].to_numpy(dtype=float)).all():
            raise ValueError('Nonfinite PCAP observation')
        hplc = sheet(archive, 'FBA_HPLC.xlsx')
        growth = sheet(archive, 'FBA_OD.xlsx')
        records = []
        for column, line in [(1, 'BW1'), (3, 'arcA')]:
            od_column = 1 if line == 'BW1' else 2
            if hplc[0][column] != line or growth[0][od_column] != line:
                raise ValueError('FBA culture header changed')
            for row_number, (hrow, orow) in enumerate(zip(hplc[2:], growth[2:], strict=True), start=3):
                if hrow[0] != orow[0]:
                    raise ValueError('Substrate and OD sample times differ')
                records.append({'culture': line, 'source_row': row_number, 'time_h': hrow[0],
                                'glucose_source_value': hrow[column], 'acetate_source_value': hrow[column + 1],
                                'OD600': orow[od_column]})
        fba = pd.DataFrame(records)
        if set(fba.culture) & set(matched['Line Name']):
            raise ValueError('Unexpected culture identity overlap; re-audit populations')
        if not np.isfinite(fba.select_dtypes('number').to_numpy()).all() or (fba[['glucose_source_value', 'acetate_source_value', 'OD600']] < 0).any().any():
            raise ValueError('Invalid FBA input observations')
        intervals = []
        for culture, group in fba.groupby('culture'):
            group = group.sort_values('time_h')
            for first, second in zip(group.to_dict('records'), group.to_dict('records')[1:]):
                duration = second['time_h'] - first['time_h']
                if duration <= 0 or min(first['OD600'], second['OD600']) <= 0:
                    raise ValueError('Invalid growth interval')
                intervals.append({'culture': culture, 'start_h': first['time_h'], 'end_h': second['time_h'],
                                  'apparent_log_OD_growth_per_h': math.log(second['OD600'] / first['OD600']) / duration,
                                  'scope': 'OD-based apparent growth assuming stable scattering-to-biomass proportionality; no dry-mass conversion or model fit.'})
    # Existing ART is public source evidence, not the frozen M4 final cohort.
    # Normalise punctuation for an explicit candidate match, then verify every
    # numeric assay value rather than declaring independent records by name.
    art_path = ROOT / 'data/raw/phase1/ART/Limonene_data_for_ART.csv'
    art = pd.read_csv(art_path)
    art['candidate_key'] = art['Line Name'].str.replace('.', '-', regex=False)
    protein_map = {column: column.split('|')[-1].split()[0] for column in protein_columns}
    comparisons = []
    for row in matched.to_dict('records'):
        existing = art[art.candidate_key == row['Line Name']]
        mappings = {'limonene_source_value_24h': '4-isopropenyl-1-methyl-cyclohexene', 'OD600_24h': 'Optical Density', **protein_map}
        for column, measurement in mappings.items():
            old = existing[existing.Type == measurement]
            if len(old) != 1:
                raise ValueError('Existing ART match is absent or ambiguous')
            comparisons.append({'line': row['Line Name'], 'measurement': measurement,
                                'absolute_difference': abs(float(row[column]) - float(old.iloc[0]['24']))})
    overlap = pd.DataFrame(comparisons)
    all_match = bool((overlap.absolute_difference <= 1e-10).all())
    report = {'version': 1, 'created_utc': now(), 'sources_verified': len(sources['files']),
              'archive_members': 11, 'PCAP_cultures': len(matched), 'pathway_proteins': len(protein_columns),
              'PCAP_sampling_time_h': 24, 'PCAP_measurement_units': 'Preserve source values. CSVs omit concentration/protein unit metadata; ART labels product mg/L but does not resolve reporting volume or protein units.',
              'FBA_cultures': sorted(fba.culture.unique().tolist()), 'FBA_records': len(fba),
              'FBA_units': 'Hours and optical density explicit. Glucose/acetate table lacks concentration units; no rate conversion assigned.',
              'FBA_PCAP_populations_disjoint': True,
              'existing_ART_source_sha256': sha(art_path),
              'ART_numeric_assays_compared': len(overlap), 'ART_all_values_match_within_1e_10': all_match,
              'ART_max_absolute_difference': float(overlap.absolute_difference.max()),
              'independent_new_PCAP_validation': False if all_match else 'unresolved',
              'downloaded_notebooks_executed': False, 'dry_mass_conversion_applied': False,
              'protein_flux_caps_fitted': False, 'production_labels_rescored': False,
              'source_code_sha256': sha(Path(__file__)), 'sources_manifest_sha256': sha(META / 'sources.json'),
              'conclusion': 'Matched PCAP endpoint records recovered; do not join unrelated FBA substrate series or count ART duplicates as independent validation. Full M3 production calibration remains unresolved.'}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='m3-alternatives-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        matched.to_csv(stage / 'PCAP_matched_endpoints.csv', index=False)
        fba.to_csv(stage / 'FBA_source_timecourses.csv', index=False)
        pd.DataFrame(intervals).to_csv(stage / 'FBA_apparent_OD_growth.csv', index=False)
        overlap.to_csv(stage / 'ART_overlap_check.csv', index=False)
        (stage / 'inspection.json').write_bytes(json_bytes(report))
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in sorted(stage.iterdir())}))
        os.rename(stage, output)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    result = inspect(parser.parse_args().output)
    print(json_bytes(result).decode())
