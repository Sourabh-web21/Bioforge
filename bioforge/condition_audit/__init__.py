"""Evidence audit and dimensional checks for the scoped M3 baseline."""

import hashlib
import math
import os
from pathlib import Path
import re
import tempfile
from urllib.request import urlopen
import xml.etree.ElementTree as ET

import openpyxl
import pandas as pd
from pypdf import PdfReader

from bioforge.common import ROOT, now, sha
from bioforge.foundation.registry import get_entry
from bioforge.foundation.storage import json_bytes, read_json

METADATA = ROOT / 'data/m3_conditions_v1'


def verify_sources(restore=False):
    manifest = read_json(METADATA / 'sources.json')
    for record in manifest['files']:
        path = (ROOT / record['path']).resolve()
        if not path.is_relative_to((ROOT / 'data/raw').resolve()):
            raise ValueError('Condition source must be under data/raw')
        if restore and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with urlopen(record['url'], timeout=60) as response:
                body = response.read(record['bytes'] + 1)
            if len(body) != record['bytes'] or hashlib.sha256(body).hexdigest() != record['sha256']:
                raise ValueError(f'Remote source differs from pinned evidence: {path.name}')
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
                staged = Path(handle.name)
                handle.write(body)
            try:
                try:
                    os.link(staged, path)
                except FileExistsError:
                    pass
            finally:
                staged.unlink()
        if not path.is_file() or sha(path) != record['sha256']:
            raise ValueError(f'Missing or changed evidence: {path.name}. Restore the pinned sources.')
    return manifest


def reporter_expression(dose_uM, *, ymin_RPU, ymax_RPU, K_uM, n):
    """Evaluate an increasing Hill reporter curve without a flux interpretation."""
    values = (dose_uM, ymin_RPU, ymax_RPU, K_uM, n)
    if not all(math.isfinite(v) for v in values) or min(dose_uM, ymin_RPU) < 0:
        raise ValueError('Reporter parameters must be finite with nonnegative dose and baseline')
    if K_uM <= 0 or n <= 0 or ymax_RPU < ymin_RPU:
        raise ValueError('Require positive K/n and maximum at least baseline')
    if dose_uM == 0:
        return ymin_RPU
    log_ratio = n * (math.log(dose_uM) - math.log(K_uM))
    # Stable logistic form for Hill occupancy avoids overflow at extreme doses.
    occupancy = 1 / (1 + math.exp(-log_ratio)) if log_ratio >= 0 else math.exp(log_ratio) / (1 + math.exp(log_ratio))
    return ymin_RPU + (ymax_RPU - ymin_RPU) * occupancy


def assay_geometry(sample_uL, diluent_uL, standard_in_diluent_mg_L):
    values = (sample_uL, diluent_uL, standard_in_diluent_mg_L)
    if not all(math.isfinite(v) for v in values) or sample_uL <= 0 or min(diluent_uL, standard_in_diluent_mg_L) < 0:
        raise ValueError('Require finite positive sample volume and nonnegative diluent/standard')
    total = sample_uL + diluent_uL
    if not math.isfinite(total):
        raise ValueError('Combined sample volume must be finite')
    return {'nominal_dilution_factor': total / sample_uL,
            'final_standard_if_diluent_is_stock_mg_L': standard_in_diluent_mg_L * (diluent_uL / total),
            'assumptions': 'Additive volumes, zero standard in sample. These are conditional preparation calculations.'}


def audit(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f'Use a new audit output directory: {output}')
    verify_sources()
    evidence = read_json(METADATA / 'evidence.json')
    root = ET.parse(ROOT / 'data/raw/m3_conditions_v1/study_bioc.xml').getroot()
    passages = [p.findtext('text') or '' for p in root.findall('.//passage')]
    if '450' not in passages[30] or 'Fifty microliters' not in passages[30] or '48 h' not in passages[30]:
        raise ValueError('Main-method source anchors changed')
    sensor = PdfReader(ROOT / 'data/raw/m3_conditions_v1/sensor_supplement.pdf')
    table = re.sub(r'\s+', ' ', sensor.pages[13].extract_text())
    if 'Genome-encoded regulators response function parameters' not in table or 'LB media' not in table:
        raise ValueError('Unexpected sensor reference table/context')
    limonene_supplement = PdfReader(ROOT / 'data/raw/limonene_route_v1/ao2c00483_si_001.pdf')
    growth = limonene_supplement.pages[2].extract_text()
    if '0, 24,' not in growth or 'and 48 hours' not in growth:
        raise ValueError('Growth figure source anchors changed')
    rows = []
    for row in evidence['sensor_reference']['rows']:
        # Check curated parameters against the source row, including ymin's
        # source scaling of 10^-3 RPU. No measured outcomes are read here.
        match = re.search(r'\b' + row['input'] + r'\s+pAJM\.\d+\s+\S+\s+\S+\s+'
                          r'([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', table)
        if match is None:
            raise ValueError(f'Sensor row not found: {row["input"]}')
        actual = list(map(float, match.groups()))
        expected = [row['ymax_RPU'], row['ymin_RPU'] * 1000, row['K_uM'], row['n']]
        if any(abs(a - b) > 1e-9 for a, b in zip(actual, expected)):
            raise ValueError('Curated sensor parameters differ from source')
        parameters = {key: row[key] for key in ('ymin_RPU', 'ymax_RPU', 'K_uM', 'n')}
        for level in row['production_levels_uM']:
            expression = reporter_expression(level, **parameters)
            rows.append({'input': row['input'], 'dose_uM': level, 'reference_promoter': row['promoter'],
                         'reference_RPU': expression,
                         'fraction_of_reference_dynamic_range': (expression - row['ymin_RPU']) / (row['ymax_RPU'] - row['ymin_RPU']),
                         'scope': 'External reporter interpolation only. No enzyme activity or flux-cap inference.'})
    workbook = openpyxl.load_workbook(ROOT / 'data/raw/phase1/Marionette/ao2c00483_si_002.xlsx', read_only=True, data_only=True)
    try:
        headers = {sheet.title: list(next(sheet.values)) for sheet in workbook}
        sheets = [{'name': sheet.title, 'rows': sheet.max_row, 'columns': sheet.max_column} for sheet in workbook]
    finally:
        workbook.close()
    # Only metadata are read from the prior protein example. None are joined to
    # the production benchmark or used to fit a predictor.
    example = pd.read_csv(ROOT / 'data/raw/phase1/ART/Limonene_data_for_ART.csv', usecols=[
        'Line Name', 'Line Description', 'Media', 'Protocol Name', 'X Units', 'Y Units'])
    context = {column: sorted(example[column].dropna().astype(str).unique().tolist())
               for column in ('Line Description', 'Media', 'Protocol Name', 'X Units', 'Y Units')}
    geometry = evidence['assay_geometry']
    conversions = assay_geometry(geometry['sample_uL'], geometry['diluent_uL'], geometry['diluent_standard_mg_L'])
    conversions['overlay_to_culture_ratios'] = [
        {'interpretation': item['label'], 'ratio': item['overlay'] / item['culture']}
        for item in geometry['interpretations_mL']]
    entry = get_entry('iML1515')
    recipe = {
        'EX_glc__D_e': 'Glucose 1%, original percentage basis retained',
        'EX_o2_e': 'Agitation 250 rpm, uptake and oxygen transfer unmeasured',
        'EX_nh4_e': 'NH4Cl 1 g/L', 'EX_so4_e': 'MgSO4 2 mM',
        'EX_mg2_e': 'MgSO4 2 mM', 'EX_ca2_e': 'CaCl2 0.1 mM',
        'EX_pi_e': 'Reported M9 phosphate salts', 'EX_na1_e': 'NaCl and sodium phosphate',
        'EX_cl_e': 'NaCl, NH4Cl and CaCl2', 'EX_k_e': 'KH2PO4',
        'EX_h2o_e': 'Aqueous medium', 'EX_h_e': 'No measured proton exchange rate',
    }
    medium = [{'exchange': rid, 'parent_default_cap_mmol_gDW_h': value,
               'study_evidence': recipe.get(rid, 'No quantitative exchange constraint identified in reviewed recipe'),
               'empirical_rate_bound': None,
               'decision': 'Default retained for conditional scenarios. Composition does not determine rate.'}
              for rid, value in entry['structure']['medium']['uptake_caps'].items()]
    report = {'version': 1, 'created_utc': now(), 'tasks': evidence['tasks'],
              'findings': evidence['findings'], 'workbook_sheets': sheets, 'workbook_headers': headers,
              'ART_example_context': context, 'assay_geometry': conversions,
              'measurement_bridge': evidence['measurement_bridge'], 'closure': evidence['closure'],
              'medium_alignment': medium,
              'empirical_uptake_ranges_assigned': False, 'enzyme_flux_caps_fitted': False,
              'production_labels_rescaled': False, 'final_scoring_repeated': False,
              'source_hashes': {p.relative_to(ROOT).as_posix(): sha(p) for p in [
                  METADATA / 'evidence.json', METADATA / 'sources.json', Path(__file__),
                  ROOT / 'bioforge/condition_audit/__main__.py', ROOT / 'data/foundation_v1/registry.json', ROOT / 'uv.lock']}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='conditions-', dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir()
        (stage / 'audit.json').write_bytes(json_bytes(report))
        pd.DataFrame(rows).to_csv(stage / 'reporter_context_diagnostics.csv', index=False)
        pd.DataFrame(medium).to_csv(stage / 'medium_alignment.csv', index=False)
        (stage / 'manifest.json').write_bytes(json_bytes({p.name: sha(p) for p in sorted(stage.iterdir())}))
        os.rename(stage, output)
    return report
