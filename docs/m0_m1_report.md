# M0 and M1 completion report

**2026-12-22 · Selected benchmark ecoli_marionette_limonene_v1**

## Outcome

Both milestones have satisfied their scoped deliverables. M0 restored and verified the archived computational workflow. M1 audited the extended collection, selected a primary-source production dataset, and froze a defensible within-study evaluation protocol. The original yeast reporter experiment remains archived. This milestone did not train a new model or score predictions on the new benchmark.

## M0. Restored baseline and software verification

| Check | Result | Evidence |
|---|---|---|
| Local environment | Python 3.14.0, all 113 locked package versions matched, `pip check` passed. Optional Playwright dependencies installed for browser regression. | [Environment and checks](../results/m0_m1/environment.json) |
| Package import | Windows checkout had an uppercase `Bioforge` folder despite the lowercase Git package paths. Restored the on-disk spelling `bioforge`. Normal `import bioforge` works. | Current package and fresh test run |
| Frozen input recovery | 12 original acquisition files and all 9 supplements restored with exact historical SHA-256 checks. Original primary-paper HTML now returns a gateway/challenge page. Obtained the same paper from its DOI-matched PMC primary publication and recorded its distinct checksum and path. | [Historical acquisition](../data/acquisition.json), [supplement manifest](../data/supplement_acquisition.json), [document recovery](../data/baseline_document_recovery.json), [restore script](../scripts/restore_baseline.py) |
| Frozen output integrity | 18 historical artifact hashes verified, including checkpoint weights, archived labels/predictions, split, calibration, selected model, yeast model and UI reports. | [Environment and checks](../results/m0_m1/environment.json) |
| Python tests | 46 passed, 0 failed, 0 errors, 0 skipped. Includes new regression checks for the documentary recovery and the frozen design-group partition. Two dependency-level SWIG deprecation warnings were emitted. | [Test report](../results/m0_m1/regression_tests.xml) |
| Browser regression | Passed in installed Chrome using an isolated run notebook. Real solver and predictor calls, FVA, 3,493 flux CSV rows, model download hash, run restoration, mobile layout, WebGL recovery and no browser page errors. | [Browser report](../results/m0_m1/browser_validation.json) |
| Automated accessibility/interaction | Zero reported violations in checked views; keyboard/modal, images, narrow layout and reaction inspection checks passed. | [Accessibility report](../results/m0_m1/accessibility_validation.json) |

The original HTML byte sequence could not be retrieved. The source verifier now recognizes a separately recorded, checksummed recovery only for the historical documentary article when the original file is absent. All numerical raw inputs continue to require their original hashes. The previous runtime compatibility record is preserved in [results/m0_m1](../results/m0_m1/previous_runtime_compatibility.json), and the [current runtime record](../results/runtime_compatibility.json) records the software-only change. The frozen training and final-access records and saved numerical outputs are unchanged. The archive's old artifact manifest is retained as a record of the earlier release.

Existing scientific limitations recorded in the [original validation report](validation_report.md), including yeast model quality findings, still apply. An operational regression test verifies software behavior and archived numerical predictions.

## M1. Collection inventory and candidate audit

The extended acquisition now contains 29 local files (61,260,274 bytes), including publisher data and metadata for the selected study. The initial acquisition yielded 27 files. Every current file was verified against its byte count and SHA-256, and the selected publisher workbook also matches the publisher's MD5. Twelve failed requests are retained in the [acquisition manifest](../outputs/bioforge-datasets/phase1_acquisition.json). Additional file-level role, provenance and license decisions are recorded in the [source inventory](../data/production_v1/source_inventory.json). Previously mutable GitHub URLs for the NOMAD files and Oyetunde mirror were checked against pinned commit URLs with identical file bytes.

| Candidate | Audited evidence | Decision for this benchmark |
|---|---|---|
| [Marionette limonene study](https://doi.org/10.1021/acsomega.2c00483) | Publisher's version-1 XLSX contains 81 full induction profiles and 540 usable absolute GC-MS concentration observations, with 6–8 per profile. Explicit pre-treatment factors and outcome unit. | Selected for local noncommercial research. |
| [Oyetunde et al.](https://doi.org/10.1371/journal.pone.0210558) | Populated mirror has 1,209 data rows with 1,128 finite nonnegative titer values from 101 reported paper IDs. All 71 titled papers in the publisher supplement match the mirror's titles. Original linked workbook returned HTTP 403 and the supplement contains only a data template. The mirror has missing strain/condition fields and the paper describes some values as estimated. | Excluded from v1. Source list concordance is insufficient to verify individual production values and units or measurement versus estimation. |
| [ART](https://art.lbl.gov/tutorials) | 330 records across 11 measurement types and 30 distinct line IDs, including 30 numeric 24-hour limonene concentrations in mg/L. Strain field is missing, culture description provides DH1 context, and measured protein/OD columns are post-treatment. | Comparison lead. Limited study size, exact data-use terms and pre-treatment coding unresolved for this release. |
| [NOMAD](https://doi.org/10.5281/zenodo.15721286) | 77 biomass, 55 glucose and 66 p-coumaric acid time-series summary rows across 11 named yeast strains, with a whitespace variant in one glucose strain ID. Model scaffold and metadata acquired. | Context for future work. Time points are dependent and the 11 named strains provide too few distinct design groups for the proposed calibration and test procedure. |
| [ELISER](https://github.com/emarquezz/ELISER-StrainDesignDB) | 15,798 distinct publication IDs, host/product/gene text data with missing annotations. Quantitative production labels absent from its table. | Literature discovery and candidate evidence. |
| [LASER](https://pmc.ncbi.nlm.nih.gov/articles/PMC5779719/) | Parsed mirror contains 456 project records, 450 distinct raw DOI strings and 638 design dictionaries. There are 518 nonnegative numeric final-titer fields, 362 of which have g/L or mg/L labels. Exact measured-row coverage, units and rights remain unverified. | Excluded from v1. |
| [MCF2Chem](https://mcf.computbiol.com/downloads.html) | Potentially valuable broad production catalogue. Official bulk downloads and current retry returned HTTP 502, legacy links returned 404. | Access unavailable. Excluded from v1; later expansion candidate. |

The [machine-readable audit](../data/production_v1/audit.json) contains row counts, missingness, candidate eligibility, source evidence and actual grouped split counts. BiGG, GEMs, genome archives and identifier catalogues were inventoried as biological model and mapping context. They do not provide measured phenotype labels themselves. Reuse terms for sources with unclear file-specific conditions are explicitly recorded and those sources are excluded from the selected supervised benchmark.

### Outstanding sources and why they are outside v1

Compatible measured intracellular fluxes, explicit enzyme activities and independent-study data would improve mechanistic validation and broader generalization. Existing CeCaFDB, PRIDE and EDD leads are documented in the [collection report](../outputs/bioforge-datasets/Phase1_Data_Collection.md). No such source was established as a condition-matched independent measurement for this engineered limonene study. These are scientific dependencies for M3/M6 and later validation, rather than prerequisites for defining and auditing this measured concentration prediction task. The selected publisher source is available and requires no blocked download. Commercial reuse would require review of the applicable noncommercial dataset/model terms.

## Frozen benchmark

The study's [publisher article](https://doi.org/10.1021/acsomega.2c00483) describes an engineered MG1655-derived E. coli marionette system and 81 tested induction profiles. The [publisher supplementary dataset](https://doi.org/10.1021/acsomega.2c00483.s002) provides the `Limonene (mg/L)` measurements, alongside control normalization and statistical results. The version-1 file was retrieved from Figshare and matched the publisher's MD5. The [publisher dataset metadata](https://api.figshare.com/v2/articles/19896280) specifies CC BY-NC 4.0.

The frozen target is the average absolute concentration from the available raw measurements for each complete induction profile, 48 hours after induction. Report the source's assay concentration in mg/L. The paper uses a separate organic extraction phase, so interpreting the source column as a directly transferable aqueous broth titer would require additional support. The normalized control response and derived statistics have been excluded from the task inputs and primary target. This is a measured product outcome and the study-specific control-normalized result remains a separate quantity.

The four predictor inputs are the planned inducer concentrations in micromolar. Outcome-derived protein/OD measures, controls' measured values, normalized values, averages and statistics are excluded from the feature allowlist. Exact values and the scope of the experiment are defined in the source protocol. The existing iML1515 model is a candidate parent-background network, and the engineered construct, production pathway, medium, induction-to-activity mapping and assay-to-flux bridge must be examined in M2–M3 before a mechanistic hybrid is justified.

### Audited inclusion and partition

| Audit item | Count |
|---|---:|
| Source rows in the measured table | 672 |
| Positive-control rows excluded | 24 |
| Configured rows for the 81 complete profiles | 648 |
| Missing concentration observations excluded | 108 |
| Valid measured concentration observations | 540 |
| Profiles with six valid observations | 54 |
| Profiles with eight valid observations | 27 |
| Distinct complete profiles | 81 |
| Independent publications | 1 |

| Frozen split | Distinct profiles | Valid observations |
|---|---:|---:|
| Development | 57 | 382 |
| Calibration | 12 | 80 |
| Final evaluation | 12 | 78 |
| Total | 81 | 540 |

Assignments are determined from input profile identities using a fixed SHA-256 ordering with seed 1729, independent of individual target magnitudes. Each source row belongs to at most one profile and every repeat of each profile stays in its partition. Development covers all designed input levels. The committed split and row audit carry feature identifiers and eligibility but no measured target values. Source values were inspected for eligibility in M1; the public study has shared experimental conditions and lacks complete day/batch IDs, so independent-study and prospective claims are deferred.

Primary metric is equal-profile MAE (mg/L). Secondary metrics include RMSE, R² where defined, rank correlation, bias and conformal-interval coverage/width. Development-only grouped tuning, separate calibration and final scoring after prediction and checkpoint freeze are specified in the protocol. Small group counts require careful uncertainty interpretation. The protocol specifies CPU-based baseline training and a bounded resource strategy for later phases.

## Artifacts and reproducibility

- [Frozen benchmark protocol](../data/production_v1/protocol.json)
- [Source inventory, checksums and reuse decisions](../data/production_v1/source_inventory.json)
- [Candidate profiling audit](../data/production_v1/audit.json)
- [Frozen group assignment and source rows](../data/production_v1/split_manifest.json)
- [Row-level eligibility decisions](../data/production_v1/row_decisions.json)
- [Reproducible audit script](../scripts/audit_phase1.py)
- [Publisher metadata snapshot](../data/production_v1/publisher_metadata.json)

From the project root, the completed local checks can be repeated using the required source files in `data/raw/` (which remains excluded from Git). UV was adopted after M0–M1 with the verified package versions preserved, so the current reproduction commands are:

```powershell
uv sync --locked --all-groups
uv run --locked python scripts/restore_baseline.py
uv run --locked python scripts/restore_phase1.py
uv run --locked python scripts/audit_phase1.py
uv run --locked python -m pytest -q
```

The acquisition manifest contains the exact download URLs and recorded hashes for the locally acquired phase-1 inputs. The audit fails on missing, duplicate or altered source files and on changed frozen output contents. Future changes to sources or evaluation strategy require new versioned benchmark records. M2 will implement the common experiment record, registry, feature/label ingestion and controlled scoring pathway for the selected task.

**M0–M1 acceptance** · Restored runnable baseline, successful current regression and browser checks, complete inventory and explicit exclusions, primary publisher-source verification, row/group audit, benchmark selection and deterministic versioned protocol. No unresolved execution blocker remains for M2 initiation. Remaining biological modelling, independent and prospective validation questions are tracked under the corresponding later milestones.
