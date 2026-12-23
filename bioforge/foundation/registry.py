"""Check and load explicitly versioned organism-specific metabolic models."""

from collections import Counter
import json
from zipfile import ZipFile

import cobra
from cobra.util.solver import linear_reaction_coefficients

from bioforge.common import sha
from .storage import METADATA, checked_source, read_json, write_frozen

SOURCES = METADATA / 'model_sources.json'
REGISTRY = METADATA / 'registry.json'


def read_model(spec):
    path, checksum = checked_source(spec['file'])
    if spec['format'] == 'cobra_json':
        model = cobra.io.load_json_model(str(path))
    elif spec['format'] == 'sbml':
        model = cobra.io.read_sbml_model(str(path))
    else:
        raise ValueError(f'Unsupported model format: {spec["format"]}')
    if model.id != spec['model_id']:
        raise ValueError(f'Model ID does not match registry: {model.id}')
    model.solver = 'glpk'
    model.solver.configuration.timeout = 30
    return model, checksum


def genome_evidence(spec):
    """Confirm the model's reference genome identity, not an engineered derivative."""
    if spec['genome_archive'] is None:
        return None
    path, checksum = checked_source(spec['genome_archive'])
    with ZipFile(path) as archive:
        reports = [n for n in archive.namelist() if n.endswith('/assembly_data_report.jsonl')]
        if len(reports) != 1:
            raise ValueError(f'Expected one assembly metadata report in {path.name}')
        lines = archive.read(reports[0]).decode('utf-8').splitlines()
        if len(lines) != 1:
            raise ValueError('Expected one reference assembly record')
        record = json.loads(lines[0])
        gene_files = [n for n in archive.namelist() if n.endswith('/genomic.gff')]
        if len(gene_files) != 1:
            raise ValueError('Expected one reference gene annotation file')
    organism = spec['organism']
    if record['accession'] != organism['assembly_accession'] or record['organism']['taxId'] != organism['taxon_id']:
        raise ValueError(f'Genome reference does not match model specification: {spec["registry_id"]}')
    return {'archive': spec['genome_archive'], 'sha256': checksum, 'assembly_accession': record['accession'],
            'taxon_id': record['organism']['taxId'], 'organism_name': record['organism']['organismName'],
            'assembly_name': record['assemblyInfo']['assemblyName'], 'gene_annotation_file': gene_files[0]}


def structure(model, spec):
    # Check the explicit registered objective against the actual model rather
    # than guessing biomass or exchanging compounds from human-readable names.
    actual = {r.id: float(c) for r, c in linear_reaction_coefficients(model).items()}
    expected = {spec['objectives']['growth']['reaction_id']: 1.0}
    if actual != expected or model.objective.direction != 'max':
        raise ValueError(f'Unexpected objective for {spec["registry_id"]}: {actual}')
    exchanges = {r.id for r in model.exchanges}
    exchange_roles = {}
    for role, reaction_id in spec['exchange_roles'].items():
        if reaction_id not in exchanges:
            raise ValueError(f'Exchange role {role} is not a model exchange: {reaction_id}')
        reaction = model.reactions.get_by_id(reaction_id)
        metabolites = reaction.metabolites
        if len(metabolites) != 1 or next(iter(metabolites.values())) != -1:
            raise ValueError(f'Unsupported boundary sign convention: {reaction_id}')
        metabolite = next(iter(metabolites))
        exchange_roles[role] = {'reaction_id': reaction_id, 'metabolite_id': metabolite.id,
                                'compartment_id': metabolite.compartment,
                                'bounds': list(reaction.bounds)}
    return {
        'counts': {'reactions': len(model.reactions), 'metabolites': len(model.metabolites), 'genes': len(model.genes)},
        'compartments': dict(sorted(model.compartments.items())),
        'metabolites_per_compartment': dict(sorted(Counter(m.compartment for m in model.metabolites).items())),
        'source_objective': actual,
        'medium': {'kind': 'published model default, not experimental medium', 'unit': 'mmol/gDW/h',
                   'uptake_caps': dict(sorted((key, float(value)) for key, value in model.medium.items()))},
        'exchange_roles': exchange_roles,
    }


def build_registry():
    sources = read_json(SOURCES)
    entries = []
    for spec in sources['models']:
        model, checksum = read_model(spec)
        entry = dict(spec, sha256=checksum, genome_evidence=genome_evidence(spec), structure=structure(model, spec))
        entries.append(entry)
    ids = [entry['registry_id'] for entry in entries]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate registry IDs')
    registry = {'schema_version': 1, 'source_spec_sha256': sha(SOURCES), 'models': entries}
    write_frozen(REGISTRY, registry)
    return registry


def get_entry(model_id):
    registry = read_json(REGISTRY)
    if registry['schema_version'] != 1 or registry['source_spec_sha256'] != sha(SOURCES):
        raise ValueError('Model source specification differs from the frozen registry')
    entries = [entry for entry in registry['models'] if entry['registry_id'] == model_id]
    if len(entries) != 1:
        raise ValueError(f'Unknown or ambiguous registry model ID: {model_id}')
    spec = next((s for s in read_json(SOURCES)['models'] if s['registry_id'] == model_id), None)
    if spec is None or any(entries[0].get(k) != v for k, v in spec.items()):
        raise ValueError('Registry entry differs from its registered source')
    return entries[0]


def load_registered_model(model_id):
    """Return a fresh model instance and its verified registry entry."""
    entry = get_entry(model_id)
    model, checksum = read_model(entry)
    if (checksum != entry['sha256'] or structure(model, entry) != entry['structure']
            or genome_evidence(entry) != entry['genome_evidence']):
        raise ValueError(f'Registered source or model structure changed: {model_id}')
    return model, entry
