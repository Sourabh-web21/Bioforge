"""Verify the pinned chemistry and construct sources for the route extension."""

import hashlib
import itertools
import os
from pathlib import Path
import re
import tempfile
from urllib.request import urlopen

from pypdf import PdfReader

from bioforge.common import ROOT, sha
from bioforge.foundation.storage import read_json

METADATA = ROOT / 'data/limonene_route_v1'
RAW = ROOT / 'data/raw/limonene_route_v1'


def flat_entries(path):
    records = {}
    for block in path.read_text(encoding='utf-8').split('///'):
        fields = {line[:12].strip(): line[12:].strip() for line in block.splitlines()
                  if line[:1].isalpha()}
        if 'ENTRY' in fields:
            records[fields['ENTRY'].split()[0]] = fields
    return records


def sources(restore=False):
    manifest = read_json(METADATA / 'sources.json')
    RAW.mkdir(parents=True, exist_ok=True)
    for record in manifest['files']:
        path = RAW / record['file']
        if restore and not path.exists():
            with urlopen(record['url'], timeout=45) as response:
                body = response.read(2_000_001)
            if len(body) > 2_000_000 or hashlib.sha256(body).hexdigest() != record['sha256']:
                raise ValueError(f'Remote source differs from the pinned snapshot: {path.name}')
            # Publish a complete file without replacing a concurrently restored source.
            with tempfile.NamedTemporaryFile(dir=RAW, delete=False) as handle:
                stage = Path(handle.name)
                handle.write(body)
            try:
                try:
                    os.link(stage, path)
                except FileExistsError:
                    pass
            finally:
                stage.unlink()
        if not path.is_file() or sha(path) != record['sha256']:
            raise ValueError(f'Missing or changed evidence: {path.name}. Run the restore-sources command.')
    return manifest


def sequence_evidence():
    """Translate the complete LS block and retain its reference differences."""
    reader = PdfReader(RAW / 'ao2c00483_si_001.pdf')
    page = reader.pages[7].extract_text()
    block = page.split('ls:')[1].split('Terminators')[0]
    dna = ''.join(re.findall(r'(?mi)^\s*([acgt]+)\s*$', block)).upper()
    dna = dna[dna.index('ATG'):]
    if len(dna) % 3:
        raise ValueError('Incomplete LS coding frame in PDF extraction')
    codons = map(''.join, itertools.product('TCAG', repeat=3))
    amino_acids = 'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'
    table = dict(zip(codons, amino_acids))
    protein = ''.join(table[dna[i:i+3]] for i in range(0, len(dna), 3))
    if not protein.endswith('*') or '*' in protein[:-1]:
        raise ValueError('LS sequence lacks a complete terminal stop or has an internal stop')
    protein = protein[:-1]
    reference = ''.join((RAW / '2ONG.fasta').read_text().splitlines()[1:])
    if len(protein) != len(reference):
        raise ValueError('LS and PDB reference lengths differ')
    differences = [{'position_1based': i + 1, 'supplement': a, 'PDB_2ONG': b}
                   for i, (a, b) in enumerate(zip(protein, reference)) if a != b]
    return {'source': '10.1021/acsomega.2c00483.s001, Note S1, page S8',
            'translated_length': len(protein), 'coding_bases_including_stop': len(dna),
            'protein_sha256': hashlib.sha256(protein.encode()).hexdigest(),
            'reference': 'PDB 2ONG, polymer entity 1, 4S-limonene synthase',
            'matching_positions': len(protein) - len(differences), 'differences': differences,
            'interpretation': 'Sequence similarity supports a 4S-function representation. Variant activity, selectivity and assay enantiomer composition remain unmeasured here.'}


def validate_chemistry(model, route):
    reactions = flat_entries(RAW / 'reactions.txt')
    compounds = flat_entries(RAW / 'compounds.txt')
    for spec in route['new_metabolites']:
        if compounds[spec['kegg']]['FORMULA'] != spec['source_formula']:
            raise ValueError(f'Source formula differs for {spec["id"]}')
        source = model.metabolites.get_by_id(spec['id']).elements
        neutral = re.fullmatch(r'C(\d+)H(\d+)(.*)', spec['source_formula'])
        expected_h = int(neutral[2]) + spec['charge']
        if source['H'] != expected_h:
            raise ValueError('Hydrogen/charge normalization differs from documented basis')
    for spec in route['reactions']:
        # Database equations describe chemical identities. Explicit protons are
        # normalized separately to the parent model's charged species.
        left, right = reactions[spec['kegg']]['EQUATION'].split(' <=> ')
        expected = {}
        for side, sign in ((left, -1), (right, 1)):
            for term in side.split(' + '):
                tokens = term.split()
                compound = tokens[-1]
                if compound == 'C00080':
                    continue
                expected[compound] = sign * (float(tokens[0]) if len(tokens) == 2 else 1)
        actual = {}
        for metabolite, coefficient in model.reactions.get_by_id(spec['id']).metabolites.items():
            if metabolite.id == 'h_c':
                continue
            aliases = metabolite.annotation['kegg.compound']
            aliases = [aliases] if isinstance(aliases, str) else aliases
            matches = set(aliases) & set(expected)
            if len(matches) != 1:
                raise ValueError(f'Unresolved KEGG identity: {metabolite.id}')
            actual[next(iter(matches))] = coefficient
        if actual != expected and actual != {key: -value for key, value in expected.items()}:
            raise ValueError(f'Added reaction differs from KEGG equation: {spec["id"]}')
        if model.reactions.get_by_id(spec['id']).check_mass_balance():
            raise ValueError(f'Added reaction is elementally or charge imbalanced: {spec["id"]}')
    return sequence_evidence()
