"""Targeted namespace reconciliation without guessing ambiguous identifiers."""

import csv
from urllib.parse import unquote
from zipfile import ZipFile

from .registry import load_registered_model
from .storage import METADATA, checked_source, write_frozen

ALIASES = {
    'compound': 'data/raw/phase1/ModelSEED/Compounds_Aliases.tsv',
    'reaction': 'data/raw/phase1/ModelSEED/Reactions_Aliases.tsv',
}


def result(candidates):
    candidates = sorted(set(candidates))
    status = 'resolved' if len(candidates) == 1 else 'ambiguous' if candidates else 'unresolved'
    return {'status': status, 'candidates': candidates, 'resolved_id': candidates[0] if len(candidates) == 1 else None}


class AliasIndex:
    def __init__(self, kind):
        if kind not in ALIASES:
            raise ValueError(f'Unknown alias kind: {kind}')
        self.path, self.sha256 = checked_source(ALIASES[kind])
        self.kind = kind
        self.index = {}
        with self.path.open(encoding='utf-8-sig', newline='') as handle:
            reader = csv.DictReader(handle, delimiter='\t')
            if reader.fieldnames != ['MS ID', 'Old MS ID', 'External ID', 'Source']:
                raise ValueError(f'Unexpected alias table header: {kind}')
            for r in reader:
                key = (r['Source'], r['External ID'])
                self.index.setdefault(key, set()).add(r['MS ID'])

    def resolve(self, namespace, identifier):
        return {'kind': self.kind, 'source_namespace': namespace, 'source_id': identifier,
                **result(self.index.get((namespace, identifier), set())), 'alias_table_sha256': self.sha256}


def gene_candidates(model, symbol):
    """Resolve an exact, strain-scoped gene ID or gene name, retaining alternatives."""
    candidates = []
    for gene in model.genes:
        if gene.id == symbol or gene.name.casefold() == symbol.casefold():
            candidates.append(gene.id)
    return result(candidates)


def reference_gene_candidates(entry, original_locus):
    """Use exact current/old locus tags from the registered NCBI GFF."""
    evidence = entry['genome_evidence']
    if evidence is None:
        return {'status': 'unresolved', 'resolved_id': None, 'candidates': [], 'evidence': 'Reference genome not established.'}
    path, checksum = checked_source(evidence['archive'])
    candidates = set()
    with ZipFile(path) as archive, archive.open(evidence['gene_annotation_file']) as raw:
        for line in raw:
            fields = line.decode('utf-8').rstrip('\n').split('\t')
            if len(fields) != 9 or fields[2] != 'gene':
                continue
            attrs = dict(item.split('=', 1) for item in fields[8].split(';') if '=' in item)
            current = unquote(attrs.get('locus_tag', ''))
            previous = unquote(attrs.get('old_locus_tag', '')).split(',')
            if current and (current == original_locus or original_locus in previous):
                candidates.add(current)
    return {**result(candidates), 'assembly': evidence['assembly_accession'], 'annotation_archive_sha256': checksum}


def reference_symbol_matches(model, entry, symbol):
    """Link an exact reference annotation symbol to model current/old locus tags."""
    evidence = entry['genome_evidence']
    model_ids = set()
    links = []
    if evidence is not None:
        path, _ = checked_source(evidence['archive'])
        with ZipFile(path) as archive, archive.open(evidence['gene_annotation_file']) as raw:
            for line in raw:
                fields = line.decode('utf-8').rstrip('\n').split('\t')
                if len(fields) != 9 or fields[2] != 'gene':
                    continue
                attrs = dict(item.split('=', 1) for item in fields[8].split(';') if '=' in item)
                names = {unquote(attrs.get(key, '')).casefold() for key in ('gene', 'Name')}
                if symbol.casefold() not in names:
                    continue
                current = unquote(attrs.get('locus_tag', ''))
                previous = unquote(attrs.get('old_locus_tag', '')).split(',')
                candidates = sorted({locus for locus in [current, *previous] if locus in model.genes})
                model_ids.update(candidates)
                links.append({'reference_locus': current, 'model_loci': candidates})
    return sorted(model_ids), links


def build_mappings():
    compounds = AliasIndex('compound')
    reactions = AliasIndex('reaction')
    models = {}
    for model_id in ('iML1515', 'iJN1463'):
        model, entry = load_registered_model(model_id)
        # These IDs are curated entry points and a small reaction/gene panel.
        # External aliases identify chemicals or reactions, never uptake rates.
        compound_rows = []
        for base_id, compartment in [('glc__D', 'e'), ('o2', 'e'), ('nh4', 'e'), ('arab__L', 'c')]:
            model_metabolite = f'{base_id}_{compartment}'
            alias = compounds.resolve('BiGG', base_id)
            compound_rows.append({'model_metabolite_id': model_metabolite, 'present_in_model': model_metabolite in model.metabolites,
                                  'chemical_alias': alias, 'scope': 'chemical identity only; no compartment or bound inference'})
        reaction_rows = []
        for rid in ('ACACT1r', 'PGI', 'EX_glc__D_e', 'EX_o2_e', 'GLCptspp'):
            reaction_rows.append({'model_reaction_id': rid, 'present_in_model': rid in model.reactions,
                                  'alias': reactions.resolve('BiGG', rid)})
        genes = []
        for symbol in ('atoB', 'pgi', 'hmgs', 'hmgr', 'glvC', 'cat', 'limonene synthase'):
            native = gene_candidates(model, symbol)
            reference_ids, reference_symbol_links = reference_symbol_matches(model, entry, symbol)
            match = result([*native['candidates'], *reference_ids])
            genome_links = [{'model_locus': locus, 'reference': reference_gene_candidates(entry, locus)} for locus in match['candidates']]
            genes.append({'reported_name': symbol, 'model_identity': match, 'native_symbol_lookup': native,
                          'reference_symbol_links': reference_symbol_links, 'reference_links': genome_links,
                          'scope': 'native reference gene lookup only; engineered construct identity or activity is unverified'})
        limonene_candidates = sorted(m.id for m in model.metabolites if 'limonene' in m.name.lower())
        models[model_id] = {'model_sha256': entry['sha256'], 'compounds': compound_rows, 'reactions': reaction_rows,
                            'genes': genes, 'limonene_model_candidates': limonene_candidates}
    output = {
        'version': 1,
        'source_hashes': {'compound_aliases': compounds.sha256, 'reaction_aliases': reactions.sha256},
        'product': {'reported_name': 'Limonene', 'identifier': 'PubChem:22311', 'identity_scope': 'connectivity-level, unspecified stereochemistry',
                    'reference': 'https://pubchem.ncbi.nlm.nih.gov/compound/22311',
                    'stereospecific_alternatives': [compounds.resolve('KEGG', 'C06099'), compounds.resolve('KEGG', 'C00521')],
                    'stereospecific_references': ['https://www.kegg.jp/entry/C06099', 'https://www.kegg.jp/entry/C00521'],
                    'assignment': 'unresolved at stereochemical/model-reaction level; do not substitute a specific enantiomer or add a sink/exchange'},
        'planned_inputs': [
            {'source_id': 'Ara', 'name': 'L-arabinose', 'chemical_alias': compounds.resolve('BiGG', 'arab__L'),
             'constraint_mapping': 'unresolved; inducer concentration is not an uptake or enzyme bound'},
            {'source_id': 'Cho', 'name': 'choline chloride', 'chemical_alias': {'status': 'unresolved'}, 'constraint_mapping': 'unresolved; salt is not automatically equivalent to model choline ion'},
            {'source_id': 'Cuma', 'name': 'cuminic acid', 'chemical_alias': {'status': 'unresolved'}, 'constraint_mapping': 'unresolved'},
            {'source_id': 'IPTG', 'name': 'isopropyl beta-D-1-thiogalactopyranoside', 'chemical_alias': {'status': 'unresolved'}, 'constraint_mapping': 'unresolved'},
        ],
        'models': models,
        'limitations': [
            'Exact ModelSEED archived aliases only; ambiguous results remain candidate lists.',
            'A model-native gene or metabolite match is not evidence that its engineered counterpart is present or active.',
            'The measured concentration cannot be represented directly as a steady-state metabolic flux.'
        ],
    }
    write_frozen(METADATA / 'identifier_mappings.json', output)
    return output
