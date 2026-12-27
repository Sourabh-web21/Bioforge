# Bioforge living progress tracker

**Last updated 2026-12-27 · Roadmap 1.4**

The [roadmap](roadmap.md) defines the final goal, workstreams, milestones and acceptance criteria. This tracker is the working record of what happened, what is currently being worked on, what remains, and how the project compares to its intended result.

## Current position

**Current phase** · M0, M1 and M2 completed within their documented scopes. See the [M0–M1 report](m0_m1_report.md) and [M2 report](m2_foundation.md).

**Active execution** · The user-requested usability improvements to the existing yeast workbench are complete and verified. M3.1 is ready for the next scientific development request.

**Last completed work** · Improved the existing workbench for researchers unfamiliar with the tool. Guided and Detailed views, editable presets, actual-run setting summaries, previous-run comparisons, exact trade-off values, zoom controls, prediction guidance and clearer evidence navigation are available. Browser integration and automated accessibility checks in both views passed, along with 52 Python tests. [Browser report](../results/ui_guided/browser_validation.json), [accessibility report](../results/ui_guided/accessibility_validation.json), [UI guide](ui_guide.md).

**Next action when work resumes** · M3.1, establish and document the condition-specific mechanistic representation for the selected limonene benchmark. Investigate the engineered pathway, medium/uptake alignment, inducer-to-activity constraints and measurement basis. The registry confirms that the parent iML1515 model has no assigned limonene metabolite or production objective. Preserve the frozen M1 split and historical scoring.

### Status guide

| Status | Meaning |
|---|---|
| Done | The stated task is complete and evidence is linked. |
| In progress | Work is currently executing or being actively evaluated. |
| Partial | Some deliverables exist and specific completion criteria remain outstanding. |
| Partial foundation | Historical implementation or evidence supports later work, with completion still dependent on the extended scientific workflow. |
| Ready | The next work can start without another milestone's results. |
| Planned | The work is scheduled for a later dependency or phase. |
| Blocked | A specific required input, result or access is missing. |
| Deferred | A later enhancement whose eligibility or value is to be revisited. |

Implementation, execution, numerical consistency, measured validation and independent validation are different evidence states. In the tables below, task completion refers to the task's stated scope. Archived preliminary modules contribute foundation evidence while next-benchmark tasks remain open. Progress is reported against concrete deliverables because task counts and percentages would obscure the differing scientific effort and evidence requirements.

## 1. Comparison against the final goal

| End-state capability | Current evidence | Current gap | Goal status |
|---|---|---|---|
| Multi-organism, traceable data library | Original reporter audit and 29 additional verified files. M2 typed experiment schema, three verified model entries, exact/ambiguous identifier reconciliation, and reproducible ingestion of 81 limonene profiles. | Integrate subsequent audited studies and organisms after evaluating their compatibility. | Partial |
| Reliable mathematical simulation under specified conditions | Archived yeast simulator. M2 common registry-backed growth scenario interface for iML1515, iJN1463 and archived yeast, with optimal and infeasible cases recorded. | Engineered strain and condition matching, model quality and measured accuracy remain M3 work. | Partial |
| Predict experimentally measured production outcomes | Three saved reporter models for one yeast study. New M1 benchmark has 81 induction profiles and 540 measured product concentrations in source mg/L, with 57/12/12 profile partition. | Train and validate eligible new models within the frozen protocol. Independent-study generalization remains future work. | Partial foundation |
| Integrated mathematical + ML predictions with uncertainty | Three statistical baselines and split-conformal reporter intervals exist. Mathematical results and reporter predictions are executed separately. | Compatible outcomes and model features, justified hybrid fit, ablations, calibration and independent comparison. | Planned |
| Supported pathway and genetic design assessment | Pathway neighborhood, equations, GPR, executed flux and 3D map available. | Validate route alternatives, candidate feasibility, bottlenecks, design method comparisons and supporting biological evidence. | Partial |
| Scientific reasoning grounded in executed tools | Deterministic typed executor/verifier, saved numerical claim fields and run provenance. Three numerical smoke tasks executed. | Evidence retrieval, independently assessable literature and pathway claims, optional LLM planning and evaluation. | Partial |
| Iterative candidate selection and experimental feedback | Restricted measured reporter replay on 175 development genotype designs with equal budgets and 10 matched seeds. Local run history exists. | Compatible production, pathway and mechanistic evidence, disagreement-guided policy, broader measured replay and supplied experimental outcome ingestion. | Partial |
| Integrated interface and research notebook | Local browser workbench, four pages, guided and detailed workflows, simulation, reporter inference, 3D graph, trade-off table and records/downloads. Current 52 Python tests, browser and automated accessibility regression passed. | Integrate future validated tools, organisms and tasks as they become available, then verify the resulting workflow. | Partial |
| Organism/product comparison and new-study validation | One retrospective reporter study. Acquired models and genomes span additional organisms. | Evaluate additional hosts independently and compare a common measured production task under compatible conditions. | Planned |
| Prospective biological validation | No prospective physical results in the repository. | Preregister predictions and obtain independent measurements through collaboration or supplied laboratory data. | Blocked by external evidence |

**Central research hypothesis** · Untested. The first reporter replay compared random, predicted mean and uncertainty-guided policies, but the compatible three-source disagreement evidence required for the original question remains outstanding.

## 2. Milestone dashboard

| Milestone | State | What is required next |
|---|---|---|
| M0 · Preserve baseline and establish management | Done | Current environment verified, archive preserved, 46 tests and browser/accessibility checks passed. [Report](m0_m1_report.md). |
| M1 · Data audit and benchmark selection | Done | 29 verified sources, candidate and row audits, primary publisher dataset selected, protocol and 57/12/12 group split frozen. [Report](m0_m1_report.md). |
| M2 · Common data foundation and model registry | Done | [Report](m2_foundation.md). Versioned schema, three-model registry, mapping evidence, protected design partitions, scenario interface and 52 passing tests. |
| M3 · Mechanistic baseline | Ready, partial foundation | Common model interface now works; establish a matched engineered-strain baseline and measured accuracy assessment for the chosen task. |
| M4 · ML and hybrid prediction | Partial foundation | Archived reporter models exist. Evaluate eligible production and hybrid comparisons. |
| M5 · Pathways and reasoning | Partial foundation | Archived reaction neighborhood and typed numerical verifier exist. Complete evidence-grounded scientific analysis and its benchmarks. |
| M6 · Iterative research and main hypothesis | Partial foundation | Reporter replay executed. The original hypothesis requires matched evidence and a new evaluation. |
| M7 · Multi-organism workbench | Partial foundation | Local workbench and additional model files exist. Validate supported additional organisms/tasks and connect the results. |
| M8 · Independent validation and research release | Planned | Requires the evaluated research workflow. Prospective validation additionally depends on real experimental outcomes. |

Three of nine roadmap milestones have met their scoped completion criteria. Later scientific tasks remain tracked according to their own deliverables and evidence.

## 3. Current task register

The linked [roadmap](roadmap.md) describes each task's deliverables and completion criteria in detail. Statuses for later tasks apply to the next extended workflow. Their prior foundations remain credited in the goal comparison and execution history.

| Task ID | Task | Status | Evidence, dependency or next action |
|---|---|---|---|
| M0.1 | Preserve and inventory the original benchmark | Done | [Validation report](validation_report.md), [model card](model_card.md), [UI validation](ui_validation_report.md). |
| M0.2 | Establish living roadmap and tracker | Done | [Roadmap](roadmap.md), this tracker and repository guidance. |
| M0.3 | Restore runtime and verify regression baseline | Done | [Environment](../results/m0_m1/environment.json), [46 tests](../results/m0_m1/regression_tests.xml), [browser](../results/m0_m1/browser_validation.json), [accessibility](../results/m0_m1/accessibility_validation.json), [document recovery](../data/baseline_document_recovery.json). |
| M1.1 | Acquire and inventory sources, versions, licenses and hashes | Done | [Manifest](../outputs/bioforge-datasets/phase1_acquisition.json) and [source inventory](../data/production_v1/source_inventory.json), all 29 local files verified, explicit exclusion decisions on insufficient provenance/terms and unavailable sources. |
| M1.2 | Profile production records and their independent groups | Done | [Candidate analysis and selected audit](../data/production_v1/audit.json), [row decisions](../data/production_v1/row_decisions.json). 81 complete design groups, 540 measured observations from one study. |
| M1.3 | Verify provenance and recover important missing sources | Done | [Publisher metadata](../data/production_v1/publisher_metadata.json), publisher checksum match, Oyetunde mirror corroboration limited to source list and excluded, MCF2Chem retry unsuccessful and excluded. [Completion report](m0_m1_report.md). |
| M1.4 | Select the strongest initial measured benchmark | Done | Publisher-supplied limonene GC-MS concentration study chosen for measured-product design-level evaluation. [Decision evidence](m0_m1_report.md). |
| M1.5 | Freeze selected task and evaluation protocol | Done | [Protocol](../data/production_v1/protocol.json), [split manifest](../data/production_v1/split_manifest.json). 57 development, 12 calibration, 12 final evaluation profiles, no group overlap. |
| M2.1 | Common experiment record and data dictionary | Done | [Typed schema](../data/foundation_v1/experiment_record.schema.json), [study context](../data/foundation_v1/study_context.json), [data dictionary](m2_foundation.md). |
| M2.2 | Organism/model registry | Done | [Registry](../data/foundation_v1/registry.json), verified model and reference assembly sources. |
| M2.3 | Targeted identifier and unit reconciliation | Done | [Mapping evidence](../data/foundation_v1/identifier_mappings.json), explicit resolved/ambiguous/unresolved results. |
| M2.4 | Ingestion, manifests, grouping and checks | Done | [Ingestion manifest](../data/foundation_v1/ingestion_manifest.json), 57/12/12 unchanged profile split, final-test labels not materialized, re-build check passes. |
| M2.5 | Generalize required simulation entry points and preserve existing functionality | Done | [Scenario and regression verification](../results/m2/verification.json), model-specific outputs, isolated solver calls, archived 18 hashes matched and 52 tests passed. |
| M3.1 | Match model, medium, constraints and objectives | Ready | M2 parent-reference registry and mapping report. Engineered pathway and condition/assay mapping required. |
| M3.2 | Execute mechanistic simulation and model quality checks | Planned | M3.1. Archived yeast implementation provides reusable logic. |
| M3.3 | Compare compatible predicted and measured endpoints | Planned | M3.2 and measured labels. |
| M3.4 | Curate material issues and test sensitivity | Planned | M3.2–M3.3 findings. |
| M3.5 | Evaluate enzyme, thermodynamic, dynamic and intervention extensions | Deferred | Relevant condition-matched data and comparison question. |
| M4.1 | Train selected measured-task statistical/ML baselines | Planned | Frozen task and eligible data. |
| M4.2 | Evaluate hybrid integration with mechanistic features | Planned | M3 and M4.1. |
| M4.3 | Calibrate uncertainty and characterize applicability | Planned | M4.1–M4.2 candidate models. |
| M4.4 | Freeze, score and report held-out comparisons | Planned | M4.1–M4.3. |
| M4.5 | Evaluate neural, graph or surrogate extensions | Deferred | Baseline results and specific data or performance need. |
| M5.1 | Structured pathway evidence representation | Planned | M2–M3 and archived pathway records. |
| M5.2 | Supported route and design assessment | Planned | M5.1 and relevant biochemical evidence. |
| M5.3 | Expand typed scientific execution and verification | Planned | M3–M5 tools and existing deterministic verifier. |
| M5.4 | Literature retrieval and evaluated LLM planning | Planned | M5.1–M5.3, independently assessable evidence and chosen reasoning method. |
| M6.1 | Define disagreement and preregister acquisition evaluation | Blocked | Requires aligned mechanistic, pathway and measured outcomes for the same candidates. |
| M6.2 | Implement matched-budget acquisition strategies | Planned | M6.1 protocol. Existing reporter replay provides reusable code. |
| M6.3 | Run measured pool replay and assess effectiveness | Planned | M6.1–M6.2. |
| M6.4 | Record hypothesis result and supplied-feedback support | Planned | M6.3 execution and evidence. |
| M7.1 | Validate an additional compatible organism/task | Planned | After the first evaluated workflow, select the host based on available evidence. |
| M7.2 | Compare supported hosts on a common outcome | Planned | Comparable measured host data and generalization evaluation. |
| M7.3 | Integrate validated scientific tools into workbench | Planned | Emerging results of M3–M7. Preserve local notebook and interface behavior. |
| M7.4 | Verify application workflows and provenance | Planned | Integrated interface and exported research artifacts. |
| M8.1 | Review scientific evidence and claims | Planned | Evaluated milestone reports and traceable inputs. |
| M8.2 | Reproduce scientific release and software testing | Planned | Selected release artifacts and environment. |
| M8.3 | Obtain and score prospective outcomes | Blocked | Requires prospective measurements from an independent laboratory or collaborator. Protocol work can proceed when the scientific task is ready. |
| M8.4 | Final research report and release documentation | Planned | Completed applicable technical and retrospective evaluations, with prospective status stated. |

## 4. Recorded execution history and metrics

These are the verified scope and findings of previously executed work, drawn from existing artifacts. They are included here so progress and later comparisons have a baseline. The archived computations and tests were carried out before the current planning session, and their scientific results were reviewed here without rerunning those experiments.

| Work or date | Result | Evidence |
|---|---|---|
| First research implementation and data audit | 289,152 raw measurements, 783 eligible repeat time series, 250 distinct genotypes from one study. 175 development, 37 calibration, 38 final test. | [Data audit](../results/data_audit.json), [split manifest](../data/split_manifest.json), [validation report](validation_report.md) |
| First yeast mechanistic benchmark | 3,493 reactions, 2,220 metabolites, 909 genes. Supplied-medium maximum growth 0.09469406/h. Numerical residuals near the 1e-7 tolerance, no measured growth accuracy estimate. 837 blocked reactions, 1,518 reported elemental/charge discrepancies and 62 unassessable reactions including pseudoreaction-related findings. Bounded MEMOTE had 13 passed, 12 failed and 139 skipped records. | [Baseline](../results/metabolic_baseline.json), [balance summary](../results/balance_summary.json), [MEMOTE](../results/memote_summary.json) |
| 2026-12-15 — frozen reporter model training and scoring | Three fitted baselines saved. Final 38-genotype MAE in AU/h: mean 49.84, ridge 38.96, development-selected Extra Trees 43.28. Tree nominal 80% interval coverage 76.3%. Final cohort already accessed. | [Frozen training](../results/frozen_training.json), [metrics](../results/final_metrics.json), [access ledger](../results/test_access.json) |
| First pathway and verified reasoning implementation | Annotated tryptophan reaction neighborhood and three numerically verified deterministic read-result tasks. Independent biological reasoning benchmark absent. | [Pathway](../results/pathway.json), [reasoning records](../results/reasoning_run.json) |
| First reporter replay | 10 matched seeds, 10 initial designs plus 20 acquisitions per seed. Mean best observed AU/h were random 282.49, predicted mean 303.94, uncertainty UCB 300.31. Predicted-mean selection achieved the highest average in this replay. | [Replay data](../results/replay_summary.json), [queries](../results/replay_queries.csv) |
| 2026-12-16 — research workbench verification | 44 pytest checks passed in archived report. Browser integration passed, including solver controls, checkpoint and CSV downloads, history restoration, mobile layout and WebGL recovery. | [Test report](../results/ui/all_tests.xml), [browser report](../results/ui/browser_validation.json), [UI validation](ui_validation_report.md) |
| 2026-12-22 — first extended data acquisition | 27 files, 61,178,401 bytes, 12 unsuccessful requests. Acquired eight published metabolic models plus NOMAD model scaffold, four reference genome packages, Oyetunde workbook from a third-party mirror and publisher supplement, ART, NOMAD, ELISER and LASER data candidates, ModelSEED aliases and catalogues. | [Collection report](../outputs/bioforge-datasets/Phase1_Data_Collection.md), [manifest](../outputs/bioforge-datasets/phase1_acquisition.json) |
| 2026-12-22 — roadmap creation and current checkout verification | Read existing evidence and rechecked all 27 local files against SHA-256 manifest. Original yeast raw input directory and local `.venv` absent. No new scientific analysis or test rerun during this session. Roadmap, tracker and repository guidance created. | This tracker, [roadmap](roadmap.md), [acquisition manifest](../outputs/bioforge-datasets/phase1_acquisition.json) |
| 2026-12-22 — M0 recovery and execution | Restored 113 locked package versions and 21 exact original acquisition/supplement files. Retrieved same-DOI alternate documentary snapshot with explicit checksums, fixed checkout capitalization and added recovery verification. 18 archived result hashes matched, 46 tests passed, browser and automated accessibility checks passed. | [M0–M1 report](m0_m1_report.md), [environment](../results/m0_m1/environment.json), [regression tests](../results/m0_m1/regression_tests.xml), [document recovery](../data/baseline_document_recovery.json) |
| 2026-12-22 — M1 publisher dataset selection and protocol freeze | 29 downloaded files verified, 12 failed acquisitions excluded. Audited candidate source counts, units, terms, provenance and missingness. Selected primary publisher limonene workbook with 540 measured observations across 81 distinct input conditions. Frozen design split 57/12/12. No new model fitting or evaluation. | [Inventory](../data/production_v1/source_inventory.json), [audit](../data/production_v1/audit.json), [protocol](../data/production_v1/protocol.json), [split](../data/production_v1/split_manifest.json) |
| 2026-12-22 — final M0–M1 verification | Repeated phase-1 source restoration and frozen audit successfully. Final Python suite again returned 46 passed, 0 failures, errors or skips, with two dependency deprecation warnings. All eight M0–M1 task IDs are done and matched to the roadmap. | [Final regression tests](../results/m0_m1/final_regression_tests.xml), [completion report](m0_m1_report.md) |
| 2026-12-22 — UV adoption at the M0–M2 boundary | Created native `uv.lock`, pinned the project to the tested Python 3.14 series and retained all 115 previous package versions. Full-group sync, dependency check, launcher setup, frozen audit and 46 regression tests passed. Historical hashes matched. Updated setup, launcher and development instructions. | [UV verification](../results/uv_migration/verification.json), [tests](../results/uv_migration/regression_tests.xml), [reproduction guide](reproducibility.md) |
| 2026-12-22 — M2 implementation and final verification | Added typed experiment schema and three checksum-verified model entries. Exact alias/NCBI mappings preserve ambiguity. First build caught a descriptive-unit mismatch; fixed the adapter and refined reference gene-symbol mapping. Repeated full builds reproduced the frozen M1 design groups and derived output hashes. Five simulations executed: four optimal with passing numerical checks, one correctly flagged infeasible. Final 52 tests passed with two existing SWIG deprecation warnings. Historical artifact hashes matched. | [M2 report](m2_foundation.md), [registry](../data/foundation_v1/registry.json), [mappings](../data/foundation_v1/identifier_mappings.json), [ingestion](../data/foundation_v1/ingestion_manifest.json), [verification](../results/m2/verification.json) |
| 2026-12-22 — early workbench usability maintenance (M7.3/M7.4 foundation) | Added guided/detailed views, editable scientific presets, result validity indicators, comparison and exact envelope table, 3D zoom, accessible mobile navigation and benchmark-specific evidence descriptions. Verified 52 tests, browser execution including all 3,493 flux rows and all 20 archived source decisions, checkpoint hash matching, history restoration, WebGL recovery, and zero automated accessibility violations across both modes and the quick-start dialog. Two existing SWIG deprecation warnings; automated and software checks do not establish biological accuracy or independent researcher usability. | [Preview](../results/ui_guided/workbench-desktop.png), [browser report](../results/ui_guided/browser_validation.json), [accessibility](../results/ui_guided/accessibility_validation.json), [regression tests](../results/ui_guided/regression_tests.xml) |

| 2026-12-26 — public-facing site restructure (M7.3/M7.4 foundation) | Replaced the four-page workbench navigation with three tabs: a scroll-told Home, the functional Lab (simulation, predictor, evidence and notebook retained in place), and a Team page with unfilled placeholder text. Home states only sourced figures: 3,493 reactions, 2,220 metabolites, 909 genes, 250 designs split 175/37/38, final mean absolute errors 49.8/39.0/43.3 AU/h, three of nine milestones. Added one public-domain NIAID E. coli micrograph with recorded checksum and attribution. No scientific code, data or API changed. Verified 47 of 52 Python tests (the 5 failures are the pre-existing missing raw inputs), browser integration including 3,493 flux rows and WebGL recovery, zero automated accessibility violations across all three tabs in both views, and no page errors at desktop or mobile widths. | [Redesign checks](../results/ui_redesign/redesign_check.json), [browser report](../results/ui_guided/browser_validation.json), [accessibility report](../results/ui_guided/accessibility_validation.json) |

| 2026-12-27 — public site rebuilt as a product front end (M7.3/M7.4 foundation) | Replaced the sidebar and status bar with a sticky top navbar and removed the project-status wording. Home opens on a Three.js schematic cell that scroll position gathers and turns, with four stylised organism meshes (budding yeast, flagellated rod, round microbe, cutaway cell) drifting past; the same meshes drift behind the Lab and the Team, where the panels are glass over them. The Lab now asks one thing at a time across four steps with chip, slider and switch controls; the footer carries a pointer-reactive network. All 3D is decorative and falls back to the full page without WebGL. No scientific code, data or API changed, and every API call and element id the tools use is unchanged. Verified 47 of 52 Python tests (the 5 failures are the pre-existing missing raw inputs), browser integration including 3,493 flux rows, the four-step walk and WebGL recovery, zero automated accessibility violations on all three tabs with every Lab step reachable by keyboard, no page errors, and no horizontal overflow at 390 px. | [Redesign checks](../results/ui_redesign/redesign_check.json), [browser report](../results/ui_guided/browser_validation.json), [accessibility report](../results/ui_guided/accessibility_validation.json) |

For every new execution record add the date, task ID(s), scope and inputs, actual commands or evidence record, resulting artifacts and observed metrics/status, unresolved limitations and next action. Small implementation steps may be grouped into a meaningful work session. Keep failed attempts and negative findings traceable through the associated run record or blocker.

## 5. Open blockers and dependencies

| Issue | Affected tasks | Current evidence and resolution path |
|---|---|---|
| Historical documentary HTML | Resolved for M0 | Original publisher HTML unavailable; alternate same-DOI primary publication recovered and verified separately. All numerical inputs retain exact original checksums. |
| Oyetunde and MCF2Chem source access | Future expansion | Oyetunde's original populated workbook is inaccessible and the mirror remains unverified at measured-row level. MCF2Chem's current retry returned 502. Both are excluded from the frozen benchmark. Their access does not block M2. |
| Source-specific reuse terms | Later source expansion | Candidate sources with unresolved rights or third-party evidence status are excluded from v1 training. The selected publisher data are CC BY-NC 4.0 and scoped to local noncommercial research. |
| Model-to-experiment compatibility, flux and pathway evidence | M2–M6 | The selected study measures concentration under a fixed engineered MG1655-derived limonene system; iML1515 is a parent-model candidate. Establish exact compatible strain/pathway/medium and meaningful features, then evaluate the appropriate mechanistic and hybrid comparisons. The concentration-to-flux bridge requires additional justified data or modelling. |
| Independent/prospective observations | M7–M8 | Existing final scoring is one retrospective reporter cohort. New independent-study data and prospective lab outcomes are needed for corresponding generalization and experimental claims. |

## 6. Current decisions and plan change history

| Date | Decision | Reason and effect |
|---|---|---|
| 2026-12-15 | Preserve the first yeast reporter benchmark and its frozen selection/scoring. | Reporter labels and product flux differ in meaning and units. Historical evidence remains useful for the defined task, with final labels already accessed. |
| 2026-12-22 | Evolve the existing repository and prioritize data quality and one production benchmark. | Existing CLI, mathematical baseline, predictors, workbench and tests provide reusable foundations. A wider data acquisition pass is available for auditing. |
| 2026-12-22 | Roadmap 1.0 established with Oyetunde/iML1515 as a candidate for evaluation. | The user asked to pause and plan. The populated workbook is a mirror and other data candidates exist. Select using the M1 audit. The original disagreement research question remains a core objective. |
| 2026-12-22 | Maintain goal comparison, task state, execution history and blockers in this file. | This creates a durable record for future sessions and allows the plan to be revised with an explicit rationale. |
| 2026-12-22 | Roadmap 1.1 records M0 and M1 completion and the selected Marionette limonene benchmark. | A primary publisher dataset with verified file checksum, explicit pre-induction inputs, measured mg/L outcome and 81 complete profiles provides a defensible within-study protocol. Oyetunde remains a later exploration candidate due to unresolved measured-row provenance. M2 is the next step; final goal and evaluation requirements are unchanged. |
| 2026-12-22 | Roadmap 1.2 adopts UV and Python 3.14 for ongoing tooling. | User requested UV adoption. Retained the verified environment's dependency versions and existing Python 3.14.0 interpreter, with `uv.lock` for ongoing installations and locked execution. Archived requirements retain their original hashes. No change to scientific task definitions or milestone status. |
| 2026-12-22 | Roadmap 1.3 records M2 completion using iML1515 as the benchmark's parent reference, iJN1463 as the additional industrial reference and the archived yeast model. | Explicit common registry and model-specific simulation satisfied M2. The native models lack an assigned limonene pathway/production objective. Parent-reference gene evidence is kept separate from engineered construct claims. Final-evaluation labels remain unmaterialized, and M3 will address the actual biochemical alignment before M4 training. |
| 2026-12-22 | Roadmap 1.4 records the user-requested early usability work on the archived yeast workbench. | Researchers new to the tool need understandable scientific controls, visual results and accessible evidence. Retained the existing scientific capabilities and validated the revised UI; M7.3 and M7.4 remain planned for the integrated multi-organism production workflow. M3.1 is next. |

| 2026-12-26 | Present the archived yeast workbench through a three-tab public site, keeping the scientific tools unchanged. | The user asked for a simpler, interactive, scroll-animated site with one functional tab, an explanatory home page and a team page, and supplied a visual reference. Home explains the work in non-specialist language and repeats the stated limitations; the Lab keeps every existing control, result and download. Only presentation changed, so the frozen benchmark, selection and scoring evidence are unaffected. M3.1 remains the next scientific task. |

When modifying the roadmap, append a dated change here identifying the prior and new direction, evidence or user request, affected milestones and impact on the final goal. Preserve historical decisions and findings. Mark in-progress tasks before starting execution, update them when meaningful results arrive, and report the completed work, evidence, limitations and next concrete task at the end of each development session.
