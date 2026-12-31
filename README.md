# Bioforge

**Project planning and progress** — [development roadmap](docs/roadmap.md) and [living progress tracker](docs/progress.md). These record the final research goal, milestones, current priorities, completed work, evidence, blockers and decision history.

**M0–M1 completed:** [completion report](docs/m0_m1_report.md). The archived reporter benchmark is operational again, and the first production protocol is frozen for 81 distinct limonene induction profiles from one E. coli study. See the [protocol](data/production_v1/protocol.json) and [audit](data/production_v1/audit.json) for its scope, source terms, data quality, group assignments and limitations.

**M2 completed:** [biological data foundation](docs/m2_foundation.md). The versioned registry supports iML1515, iJN1463 and the archived yeast reconstruction. The limonene dataset uses a common experiment schema, verified identifier mappings and frozen profile partitions. The foundation loader protects final labels, with access reserved for the controlled M4 scorer. The registry-backed CLI is available through `uv run --locked python -m bioforge.foundation` after data recovery and the `build` subcommand.

The December 30 [M3–M4 report](docs/m3_m4_report.md) documents the parent-model numerical assessment and first measured-production comparison. Development-selected Extra Trees achieved 2.31 mg/L MAE on 12 final limonene profiles. Its nominal 80% intervals covered 12/12 profile means. [Checkpoints and training](results/production_v1/run_001/training.json), [scores](results/production_v1/scoring_001/scores.json) and the [final-access ledger](results/production_v1/final_access.json) are available. Predictions apply within the studied engineered system and induction levels. Mechanistic calibration, hybrid prediction and independent-study validation remain open. The current scope prioritizes E. coli production, retains the yeast workflow and P. putida simulation reference, and conditions further expansion on measured evidence.

The [limonene pathway extension](docs/limonene_route.md) adds nine balanced enzyme functions and an explicit secretion objective to iML1515. Source evidence, sequence differences, conditional production envelope, flux sensitivities and knockout controls are recorded. [Exported model and assessment](results/m3_route_v1/run_003/assessment.json) are available in JSON and SBML. Use `uv run --locked python -m bioforge.limonene` for source restoration, versioned builds and flux scenarios.

M3's earlier computational baseline is preserved. Full evidence closure was reopened at the user's request and remains partial. The [resolution assessment](docs/m3_resolution.md) adds a source-supported strain derivative, an explicit flux-to-assay calculator and external growth comparisons, including negative joint-feasibility results. Study-specific uptake/activity, biomass/assay inputs and mechanistic concentration accuracy remain unresolved in the [requirement register](data/m3_resolution_v1/gaps.json). Use `uv run --locked python -m bioforge.m3_validation --output NEW_DIRECTORY` to reproduce the new assessment. The earlier [condition audit](docs/m3_condition_audit.md), original production labels and scoring history are retained.

The [alternative M3 data audit](docs/m3_alternatives.md) recovers matched PCAP endpoints, verifies exact ART overlap and separates unrelated substrate time courses. Eleven new source snapshots and 80 passing tests are recorded. Full mechanistic production validation remains unresolved.

The [supported-work report](docs/eligible_completion.md) records structured pathway evidence, eighteen conditional interventions and new E. coli Lab tools. The [task register](data/workflow_v1/task_status.json) distinguishes completed, partial, blocked and optional deferred work.

**M5 computational stage completed:** [route and evidence evaluation](docs/m5_completion.md). Approved-source search, cited structured claim checking and a common-growth route comparison are available in Lab. The source-reference benchmark retains its known retrieval miss and does not claim independent expert or experimental validation.

**Interactive workbench:** run `uv run --locked python -m bioforge_ui` and open **http://127.0.0.1:8765**. On Windows, `./Start-Bioforge.ps1` synchronizes the UV-managed environment, starts the local server and opens your browser. Guided mode provides example settings, readable simulation results, trade-off charts and contextual explanations. Detailed mode expands the scientific controls and evidence. Both provide nutrient and knockout controls, executed FBA/pFBA/FVA calculations, a rotatable 3D reaction map, the frozen reporter predictors, evidence pages, and a downloadable run notebook. See the [UI guide](docs/ui_guide.md), [design and image credits](docs/ui_design.md), [current browser checks](results/ui_guided/browser_validation.json), and [archived UI verification](docs/ui_validation_report.md).

![Bioforge guided metabolic workbench](results/ui_guided/workbench-desktop.png)

Reference microscopy imagery supplies species context. The 3D network is a schematic model view, not physical whole-cell dynamics. Explanatory overlays distinguish flux, growth, reporter fluorescence, uncertainty, and measured production. The original scientific limitations remain visible.

The three final fitted models are included in [results/checkpoints](results/checkpoints): [mean.joblib](results/checkpoints/mean.joblib), [ridge.joblib](results/checkpoints/ridge.joblib), and [trees.joblib](results/checkpoints/trees.joblib). Each contains its fitted preprocessing and estimator. See [model loading and provenance](docs/model_artifacts.md), [calibration settings](results/calibration.json), and [frozen training record](results/frozen_training.json). The development-selected model is `trees`; all three evaluated baselines are provided.

Bioforge is a reproducible computational biology research prototype connecting metabolic simulation, pathway records, verified numerical reasoning, and iterative candidate selection. It estimates what a reaction network permits, then checks narrowly defined predictions against measured data.

**Executed first benchmark; original research hypothesis remains untested.** Selected data: 250 yeast promoter combinations from one study, split into 175 development / 37 calibration / 38 final-test groups. Outcome: whole-well GFP reporter slope (AU/h), **not tryptophan titer**. Three models were fitted and saved. The development-selected tree model achieved final MAE **43.28 AU/h**; ridge **38.96**; mean baseline **49.84**. Final cohort: 38 distinct designs, one study, shared-batch limitations. Nominal 80% tree intervals covered 76.3%. No prospective physical experiments were performed.

The source yeast GEM runs FBA, pFBA, selected FVA, perturbations, a production envelope and uptake sensitivity. QC found blocked and imbalanced/unassessable reactions; solver success is not biological accuracy. The reporter replay did not show an advantage for uncertainty UCB over predicted-mean selection. No flux-to-fluorescence residual hybrid was fitted because the units and meanings do not align.

Read the [validation report](docs/validation_report.md), [dataset decisions](docs/dataset_decisions.md), [biology guide](docs/biology_for_beginners.md), [leakage audit](docs/leakage_audit.md), [methods and metrics](docs/methods_and_metrics.md), [model card](docs/model_card.md), [related work](docs/related_work.md) and [reproduction instructions](docs/reproducibility.md). Original catalogues under outputs/ were preserved.

Quick start in PowerShell with [UV](https://docs.astral.sh/uv/getting-started/installation/) and the tested Python 3.14 series. UV manages the local `.venv` using the committed [lockfile](uv.lock).

```powershell
uv sync --locked --all-groups
uv run --locked python -m bioforge_ui
```

To restore the data and verify the current benchmark, see the [reproducibility guide](docs/reproducibility.md). Run the Python tests with `uv run --locked python -m pytest -q` after restoring the required raw inputs.

Fresh installation/data acquisition and bounded MEMOTE commands are in the reproduction guide. No paid API key is required. Dependencies and raw files are bounded; no large omics or pretrained-weight download is needed. The CLI supports audit, metabolic, train, infer, score, replay, reason and plot separately. Eligible checkpoints live under results/checkpoints; raw source data are under data/raw and excluded from Git. File-level licensing restrictions and uncertainties are retained in data/dataset_decisions.json.

![Held-out reporter predictions](results/figures/observed_predicted.png)

The plot uses the locked final reporter cohort; no titer claim follows. [All figure captions](results/figures/captions.json), [raw final metrics](results/final_metrics.json), [raw predictions](results/final_predictions.csv), [training logs](results/training_logs.json), [software test results](results/software_tests.xml), and [MEMOTE summary](results/memote_summary.json) are reviewable.

Scientific limits include steady state, incomplete regulation, generic model/medium mismatch, uncertain thermodynamics and kinetics, small single-study data, shared batches, publication/assembly selection, missing negative outcomes, historical model curation overlap, possible public-data exposure, extrapolation and no prospective experiments. Typed deterministic reasoning is implemented; an independently validated AI scientist or pathway generator is not. The original three-source disagreement question needs aligned independent production/flux/pathway evidence before it can be tested.
