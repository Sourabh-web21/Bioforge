"""Inspect acquired public M3 calibration leads without changing model inputs."""

import argparse
import json
import math
import os
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import openpyxl
import pandas as pd
from pypdf import PdfReader

from bioforge.common import ROOT, now, sha
from bioforge.foundation.storage import json_bytes, read_json

METADATA = ROOT / 'data/m3_evidence_search_v1'
RAW = ROOT / 'data/raw/m3_evidence_search_v1'


def inspect_sources(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Use a new versioned output directory')
    manifest = read_json(METADATA / 'source_manifest.json')
    for record in manifest['files']:
        path = ROOT / record['path']
        if sha(path) != record['sha256'] or path.stat().st_size != record['bytes']:
            raise ValueError(f'Source changed: {path.name}')
    publisher = read_json(RAW / 'publisher_supplements.json')
    workbook_path = ROOT / 'data/raw/phase1/Marionette/ao2c00483_si_002.xlsx'
    workbook = openpyxl.load_workbook(workbook_path, read_only=False, data_only=False)
    try:
        workbook_inspection = []
        for sheet in workbook:
            formulas = [cell for row in sheet for cell in row if cell.data_type == 'f']
            workbook_inspection.append({'sheet': sheet.title, 'state': sheet.sheet_state,
                                        'rows': sheet.max_row, 'columns': sheet.max_column,
                                        'formula_count': len(formulas),
                                        'formula_columns': sorted({c.column_letter for c in formulas}),
                                        'comment_count': sum(c.comment is not None for row in sheet for c in row)})
        defined_names = list(workbook.defined_names)
    finally:
        workbook.close()
    with ZipFile(workbook_path) as archive:
        embedded = [name for name in archive.namelist() if any(
            word in name.lower() for word in ('embedding', 'external', 'custom', 'comments'))]
    growth_book = openpyxl.load_workbook(RAW / 'B4_Fig.xlsx', read_only=True, data_only=True)
    try:
        rows = list(growth_book['raw data'].values)
    finally:
        growth_book.close()
    records = []
    for column in (0, 3, 6, 9):
        if rows[1][column:column+2] != ('Time (min)', 'cells/ml'):
            raise ValueError('Unexpected external-growth units')
        series = 0
        previous = None
        for source_row, row in enumerate(rows[2:], start=3):
            time, density = row[column:column+2]
            if not isinstance(time, (int, float)) or not isinstance(density, (int, float)):
                raise ValueError('Missing external-growth time or density')
            if not math.isfinite(time) or not math.isfinite(density) or min(time, density) < 0:
                raise ValueError('Invalid external-growth measurement')
            if time == 0:
                series += 1
            elif previous is None or time <= previous:
                raise ValueError('Non-increasing time inside a growth series')
            records.append({'study_doi': '10.1371/journal.pcbi.1008817',
                            'glucose_header_raw': rows[0][column],
                            'series_block_index': series, 'time_min': time,
                            'cell_density_source_cells_ml': density,
                            'source_row': source_row, 'source_density_column_1based': column + 2})
            previous = time
        if series != 3:
            raise ValueError('Expected three growth series per glucose condition')
    frame = pd.DataFrame(records)
    groups = frame.groupby(['glucose_header_raw', 'series_block_index'])
    if len(groups) != 12 or len(frame) != 876:
        raise ValueError('External growth coverage differs from inspected source')
    if any(list(group.time_min) != list(range(0, 1441, 20)) for _, group in groups):
        raise ValueError('External growth time grid differs from inspected source')
    commit = manifest['copasi_commit']
    with ZipFile(RAW / 'copasi_pinned.zip') as archive:
        members = archive.namelist()
        if not all(name.startswith('CBioOmics_COPASI-' + commit + '/') for name in members):
            raise ValueError('Archive commit prefix differs from manifest')
        filename = next(name for name in members if name.endswith('npj_model/npj_model.cps'))
        body = archive.read(filename)
        model = ET.fromstring(body)
        ns = {'c': model.tag.split('}')[0].strip('{')}
        external_files = sorted({node.attrib['value'] for node in model.findall('.//c:Parameter', ns)
                                 if node.attrib.get('name') == 'File Name'})
        copasi = {'commit': commit, 'model_file': filename, 'model_bytes': len(body),
                  'species': len(model.findall('.//c:Model/c:ListOfMetabolites/c:Metabolite', ns)),
                  'reactions': len(model.findall('.//c:Model/c:ListOfReactions/c:Reaction', ns)),
                  'raw_unit_attributes': model.find('c:Model', ns).attrib,
                  'external_experiment_files': external_files,
                  'archive_file_names': [name for name in members if not name.endswith('/')],
                  'referenced_experiment_basename_in_archive': any(
                      name.endswith('May_2023_avg_1stPhase.txt') for name in members)}
    with ZipFile(RAW / 'systems_supplement.docx') as archive:
        document = ET.fromstring(archive.read('word/document.xml'))
        ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        tables = document.findall('.//w:tbl', ns)
        captions = []
        for paragraph in document.findall('.//w:p', ns):
            text = ''.join(t.text or '' for t in paragraph.findall('.//w:t', ns))
            if text.startswith('Supplementary Table'):
                captions.append(text)
        supplement = {'table_count': len(tables), 'table_captions': captions,
                      'embedded_spreadsheets_or_chart_parts': [name for name in archive.namelist()
                                                             if 'embeddings/' in name or 'charts/' in name]}
    uptake_text = '\n'.join(page.extract_text() for page in PdfReader(RAW / 'MG1655_uptake.pdf').pages)
    if '4.36' not in uptake_text or '0.27' not in uptake_text or '0.36' not in uptake_text:
        raise ValueError('Measured uptake source anchors changed')
    report = {'version': 1, 'created_utc': now(),
              'source_manifest_sha256': sha(METADATA / 'source_manifest.json'),
              'inspector_sha256': sha(Path(__file__)),
              'publisher_supplements': [{'article_id': x['id'], 'doi': x['doi']} for x in publisher],
              'original_workbook': {'sheets': workbook_inspection, 'defined_names': defined_names,
                                    'embedded_parts': embedded, 'scope': 'Workbook structure and formulas inspected. No model fitting or final scoring.'},
              'external_growth': {'series': len(groups), 'observations': len(frame),
                                  'time_min': [0, 1440], 'interval_min': 20,
                                  'unit': 'cells/ml, source label, paper describes CFU-calibrated OD',
                                  'series_identity': 'Block index inferred from time resets, no author batch IDs supplied',
                                  'dry_mass_conversion': None},
              'external_MG1655_reference': {'doi': '10.1002/bit.26446', 'table': 3, 'temperature_C': 30,
                                            'growth_per_h': 0.36, 'reported_growth_plus_minus': 0.01,
                                            'glucose_uptake_mmol_gDW_h': 4.36, 'reported_uptake_plus_minus': 0.27,
                                            'medium_glucose_g_L': 4, 'preculture_label': 'PcL,MM',
                                            'uncertainty_basis': 'Reported plus/minus retained, no confidence interval inferred',
                                            'scope': 'External wild-type experiment, uncalibrated for Marionette limonene.'},
              'copasi_snapshot': copasi, 'systems_supplement': supplement,
              'direct_Marionette_calibration_recovered': False,
              'parameters_transferred_to_existing_models': False,
              'new_final_scoring': False}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='m3-search-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        frame.to_csv(stage / 'external_MG1655_growth.csv', index=False)
        (stage / 'inspection.json').write_bytes(json_bytes(report))
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in sorted(stage.iterdir())}))
        os.rename(stage, output)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    result = inspect_sources(parser.parse_args().output)
    print(json.dumps({key: result[key] for key in ('external_growth', 'external_MG1655_reference',
                                                   'direct_Marionette_calibration_recovered')}, indent=2))
