# M2 completion report and biological data foundation

**2026-12-22 · foundation_v1 · ecoli_marionette_limonene_v1**

M2 implements a reusable, versioned experiment record, model registry, identifier reconciliation, split-aware ingestion and model-specific simulation interface. The selected benchmark remains the frozen M1 limonene task. Model features, hybrid training and final evaluation belong to later milestones.

## 1. Deliverables and acceptance

| Task | Delivered | Evidence |
|---|---|---|
| M2.1 | Typed experiment/context, measurement and provenance records with original and canonical units, including nullable strain/assembly, day and replicate metadata | [Schema](../data/foundation_v1/experiment_record.schema.json), [study context](../data/foundation_v1/study_context.json), [implementation](../bioforge/foundation/schema.py) |
| M2.2 | Hash-verified registry of the selected E. coli parent model, a second industrial bacterial model and the archived yeast reference, including model-specific identifiers, medium, objectives and reference-genome metadata | [Registry](../data/foundation_v1/registry.json), [registered sources](../data/foundation_v1/model_sources.json), [implementation](../bioforge/foundation/registry.py) |
| M2.3 | Targeted ModelSEED alias lookup, source-specific model gene and NCBI reference-annotation reconciliation, preserved unresolved and ambiguous candidates | [Mapping report](../data/foundation_v1/identifier_mappings.json), [implementation](../bioforge/foundation/identifiers.py) |
| M2.4 | Source-verified ingestion, design-level aggregation, isolated partitions, deterministic M1 split reproduction, explicit final-label access boundary, and checksummed local derived files | [Ingestion manifest](../data/foundation_v1/ingestion_manifest.json), [implementation](../bioforge/foundation/ingestion.py) |
| M2.5 | Common model-specific scenario interface, FBA/pFBA/selected FVA execution, explicit uptake restrictions, infeasibility and numerical-status reporting, regression-tested historical workflow | [Simulation interface](../bioforge/foundation/simulation.py), [CLI](../bioforge/foundation/__main__.py), [M2 verification](../results/m2/verification.json) |

The reusable interface runs from a new `bioforge.foundation` subpackage. The existing top-level scientific CLI, local workbench, original data manifests and trained checkpoint behavior remain compatible. The source evidence and earlier numerical artifacts retain their recorded hashes. The initial build exposed a mismatch between the M1 descriptive feature-unit string and the unit-normalization code. The adapter now explicitly validates the documented unit description and converts the actual micromolar values. A subsequent mapping review refined exact old/current locus-tag reconciliation, including the P. putida `pgi` ambiguity. The final complete build reproduces without drift.

## 2. Common experiment record and data dictionary

The [record schema](../data/foundation_v1/experiment_record.schema.json) is generated from Pydantic models and checked during ingestion. A record represents one source observation, with separate study context, design group and observation identity. The adapter is specific to the selected study, and the schema also expresses other explicitly defined outcomes, including metabolic flux, growth rate and reporter slope.

| Field | Meaning |
|---|---|
| `schema_version`, `benchmark_id`, `record_id` | Versioned data contract, frozen task, unique source record identity |
| `context.study_id`, `paper_doi`, `dataset_doi`, `license` | Study identity, citation, data source and reuse scope |
| `context.organism` | Taxon and strain; engineered assembly is unknown, parent reference strain/taxon/assembly are explicit |
| `context.genetic_context` | Source-supported engineered background and construct description; unknown enzyme/flux effects preserved |
| `context.medium`, `context.conditions` | Reported culture and medium context; original condition units and interpretation retained |
| `context.product` | Reported product name, reference namespace/ID and chemical identity scope |
| `design_id`, `observation_id` | Frozen unique profile identity and source observation identity |
| `biological_replicate_id`, `batch_id` | Unknown for this workbook, represented by `null` |
| `split` | Development, calibration or final test, inherited from M1 |
| `inputs` | Four planned induction-profile quantities with original and canonical units |
| `outcome` | Explicit measured/estimated/simulated kind, outcome type, quantity, measurement time and basis |
| `provenance` | Source file, SHA-256, sheet, row, DOI and publisher version |

Quantity records include original value/unit, standardized value/unit and multiplication factor. Micromolar is canonicalized to `umol/L` with factor 1. Source concentration is retained in `mg/L` with factor 1. The source time is 48 h after induction. Unit conversion is dimension-preserving and validated, including rejection of incompatible outcome types and nonfinite quantities. No quantitative mapping from reported culture composition to metabolic uptake is inferred.

The [study context](../data/foundation_v1/study_context.json) records verified fixed conditions from the [primary study](https://doi.org/10.1021/acsomega.2c00483). The engineered MG1655 derivative lacks a verified modified genome assembly in this dataset. The parent reference match is `GCF_000005845.2`. Limonene is recorded at the connectivity level ([PubChem CID 22311](https://pubchem.ncbi.nlm.nih.gov/compound/22311)); the source outcome column has insufficient stereochemical specificity for assignment of a particular enantiomer.

## 3. Model registry and identifier reconciliation

| Registry ID | Biological reference | Reactions / metabolites / genes | Scope |
|---|---|---|---|
| `iML1515` | E. coli K-12 MG1655, assembly `GCF_000005845.2` | 2,712 / 1,877 / 1,516 | Parent-background candidate for the engineered study |
| `iJN1463` | P. putida KT2440, assembly `GCF_000007565.2` | 2,927 / 2,153 / 1,462 | Second industrial model reference for reusable simulation |
| `yeast_7_6_archive` | Archived S. cerevisiae 7.6 reconstruction, exact strain/assembly unestablished | 3,493 / 2,220 / 909 | Historical reference and workflow compatibility |

The [registry](../data/foundation_v1/registry.json) records the exact model source, version, license scope, SHA-256, compartments, model reaction/gene identifier conventions, model-native exchange IDs, objective and complete default uptake caps. NCBI assembly reports and GFF locations were verified for both bacterial models. The new interface currently supports their registered growth objectives. The archived yeast workbench continues to expose its earlier tryptophan scenario tools. Additional M1 catalogue entries remain available for future evaluated expansion.

Identifier reconciliation uses exact namespace matches from the archived ModelSEED alias files, exact model-native gene IDs/names and current/old locus tags from the matching reference GFF. Examples from executed mapping:

| Query | Result |
|---|---|
| BiGG `glc__D`, `o2` | Unique ModelSEED aliases `cpd00027`, `cpd00007` |
| BiGG `nh4` | Three competing ModelSEED IDs retained, no selected alias |
| BiGG `ACACT1r`, `PGI` | Unique ModelSEED reaction aliases `rxn00178`, `rxn00558` |
| Native E. coli `atoB` | Model `b2224` and exact MG1655 reference locus `b2224` |
| Native P. putida `atoB` | Model `PP_3123`, current reference locus `PP_RS16285` via old locus tag |
| Reference P. putida `pgi` | Two model candidates `PP_1808` and `PP_4701`; neither selected |
| Inducer Ara | Exact L-arabinose chemical alias, no uptake-bound mapping |
| Cho, Cuma and IPTG | Original identities retained, model constraint mapping unresolved |
| Study limonene product | No limonene metabolite found in either registered parent bacterial model; stereospecific KEGG alternatives retained as alternatives only |

The result records source namespace, original identifier, sorted candidates, resolution status, and relevant source hash. Gene mapping is specific to its reference organism. Matching a native gene does not establish the identity or activity of an engineered pathway enzyme. In the selected study the target pathway is heterologous, and appropriate model construction and condition matching remain M3 work.

## 4. Ingestion, leakage controls and split access

The `build` command validates the pinned workbook's SHA-256 and publisher MD5, its header, the M1 protocol and row decisions, and reproduces the SHA-256-based design split from the planned inputs. Every recorded source row is checked against the design identity, its partition and eligibility. All eligible measurements are schema validated, including valid final-partition measurements for source quality checks. Controls and missing cells are excluded according to M1.

| Partition | Unique designs | Validated source observations | Locally materialized labels |
|---|---:|---:|---|
| Development | 57 | 382 | Profile means and original observation records |
| Calibration | 12 | 80 | Profile means and original observation records |
| Final test | 12 | 78 | No labels materialized |
| Total | 81 | 540 | 462 development/calibration observation records materialized |

The 24 positive-control rows and 108 missing observations remain excluded. Features consist of `design_id` for grouping and the four planned profile columns `Ara`, `Cho`, `Cuma`, `IPTG` in micromolar. The label is `target_mg_L`, computed as the arithmetic mean of eligible raw concentrations for each design. The loader returns features by default and joins labels only for an explicitly requested development or calibration partition. It rejects final-test label access and unregistered split names. The final-test feature file has no concentration column, and no final-test label file or full final-test measurement-record export is created. A later M4 scorer will access the original public workbook only after prediction/checkpoint/calibration freeze and record the scoring ledger. M1–M2 inspected raw values for record validity, and no final evaluation or model training was executed.

Derived files are written to the Git-ignored `data/raw/derived/foundation_v1/ecoli_marionette_limonene_v1/`, protecting the locally licensed measurements and allowing regeneration from source. The tracked ingestion manifest includes file hashes, source/metadata/protocol hashes, split counts and label-access policy. The program rejects drifted artifacts and publishes a complete derived directory via a staging directory. Repeated builds verify the same frozen metadata and output bytes. The benchmark data are publicly sourced and the separation is an auditable software workflow boundary, rather than a claim of a confidential experimental test.

## 5. Executed model scenarios

These are model-supported calculations with each published model's supplied medium, including optional uptake restrictions expressed in `mmol/gDW/h`. Growth values are per hour, following each registered biomass objective. They are independent model scenarios under different media and do not establish measured organism performance or product titers.

| Executed scenario | Status | Calculated growth (1/h) | Numerical constraint check |
|---|---|---:|---|
| [iML1515 default FBA](../results/m2/ecoli_growth.json) | Optimal | 0.876997 | Passed |
| [iJN1463 default FBA](../results/m2/putida_growth.json) | Optimal | 0.586118 | Passed |
| [Archived yeast default FBA](../results/m2/yeast_growth.json) | Optimal | 0.094694 | Passed (near tolerance) |
| [iML1515, glucose uptake cap 5, pFBA/FVA](../results/m2/ecoli_restricted_pfba.json) | Optimal | 0.425596 | Passed |
| [iJN1463, oxygen uptake cap 0](../results/m2/putida_oxygen_restricted.json) | Infeasible | Unavailable | Feasible solution unavailable |

The scenario interface loads a fresh checksum-verified model for each call and checks its structure, objective, medium and reference metadata. The optional nutrient caps restrict the published uptake bounds. Parsimonious FBA reports the actual registered biomass reaction flux and selected FVA ranges are computed relative to the optimum. Repeated baseline scenarios after a constraint change produced the same original result. Infeasibility is recorded with a missing growth value. The existing yeast calculation and archived workbench remain available through their prior interfaces.

## 6. Reproduction and use

```powershell
uv sync --locked --all-groups
uv run --locked python scripts/restore_baseline.py
uv run --locked python scripts/restore_phase1.py
uv run --locked python -m bioforge.foundation build
uv run --locked python -m bioforge.foundation model iML1515
uv run --locked python -m bioforge.foundation partition development --include-labels
uv run --locked python -m bioforge.foundation partition final_test
uv run --locked python -m bioforge.foundation simulate --model iML1515 --method pfba --glucose-cap 5 --fva
uv run --locked python -m bioforge.foundation simulate --model iJN1463
uv run --locked python -m pytest -q
```

For subsequent ML work, the same partition interface is available programmatically:

```python
from bioforge.foundation.ingestion import load_partition

development = load_partition('development', include_labels=True)
calibration = load_partition('calibration', include_labels=True)
test_features = load_partition('final_test')
```

## 7. Verification and completion boundary

The [final regression report](../results/m2/final_regression_tests.xml) records 52 passing tests, no failures or skips, with two previously observed SWIG dependency deprecation warnings. Six M2 tests cover units, registry identity, exact and ambiguous mappings, partition integrity, grouped label arithmetic, invalid split/label access, source-row drift, and solver/isolation behavior. The [verification record](../results/m2/verification.json) includes all three model sources, artifact hashes, repeated-build confirmation, 18 unchanged historical result hashes and the executed scenario summaries.

**M2 acceptance met.** The data and modelling foundations are available for the next step. M3 requires establishing a defensible condition-specific mechanistic representation of the engineered limonene system or documenting the evidence needed for such a representation. Inducer concentrations require a supported activity/constraint mapping and measured GC-MS concentrations require an explicit measurement bridge for a flux-to-concentration comparison. Neither is introduced by the common data interface. M4 remains responsible for supervised training, calibration and controlled final scoring.
