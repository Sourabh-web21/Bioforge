# Bioforge

**Interactive workbench:** run `& ./.venv/Scripts/python.exe -m bioforge_ui` and open **http://127.0.0.1:8765**. On Windows, `./Start-Bioforge.ps1` starts the local server and opens your browser. The interface provides nutrient and knockout controls, executed FBA/pFBA/FVA calculations, a rotatable 3D reaction map, the frozen reporter predictors, evidence pages, and a downloadable run notebook. See the [UI guide](docs/ui_guide.md), [design and image credits](docs/ui_design.md), and [UI verification](docs/ui_validation_report.md).

![Bioforge metabolic workbench](results/ui/workbench-desktop.png)

Reference microscopy imagery supplies species context. The 3D network is a schematic model view, not physical whole-cell dynamics. Explanatory overlays distinguish flux, growth, reporter fluorescence, uncertainty, and measured production. The original scientific limitations remain visible.

The three final fitted models are included in [results/checkpoints](results/checkpoints): [mean.joblib](results/checkpoints/mean.joblib), [ridge.joblib](results/checkpoints/ridge.joblib), and [trees.joblib](results/checkpoints/trees.joblib). Each contains its fitted preprocessing and estimator. See [model loading and provenance](docs/model_artifacts.md), [calibration settings](results/calibration.json), and [frozen training record](results/frozen_training.json). The development-selected model is `trees`; all three evaluated baselines are provided.

Bioforge is a reproducible computational biology research prototype connecting metabolic simulation, pathway records, verified numerical reasoning, and iterative candidate selection. It estimates what a reaction network permits, then checks narrowly defined predictions against measured data.

**Executed first benchmark; original research hypothesis remains untested.** Selected data: 250 yeast promoter combinations from one study, split into 175 development / 37 calibration / 38 final-test groups. Outcome: whole-well GFP reporter slope (AU/h), **not tryptophan titer**. Three models were fitted and saved. The development-selected tree model achieved final MAE **43.28 AU/h**; ridge **38.96**; mean baseline **49.84**. Final cohort: 38 distinct designs, one study, shared-batch limitations. Nominal 80% tree intervals covered 76.3%. No prospective physical experiments were performed.

The source yeast GEM runs FBA, pFBA, selected FVA, perturbations, a production envelope and uptake sensitivity. QC found blocked and imbalanced/unassessable reactions; solver success is not biological accuracy. The reporter replay did not show an advantage for uncertainty UCB over predicted-mean selection. No flux-to-fluorescence residual hybrid was fitted because the units and meanings do not align.

Read the [validation report](docs/validation_report.md), [dataset decisions](docs/dataset_decisions.md), [biology guide](docs/biology_for_beginners.md), [leakage audit](docs/leakage_audit.md), [methods and metrics](docs/methods_and_metrics.md), [model card](docs/model_card.md), [related work](docs/related_work.md) and [reproduction instructions](docs/reproducibility.md). Original catalogues under outputs/ were preserved.

Quick start in PowerShell, with the existing environment:

```powershell
& ./.venv/Scripts/python.exe -m bioforge all
& ./.venv/Scripts/python.exe -m pytest -q
```

Fresh installation/data acquisition and bounded MEMOTE commands are in the reproduction guide. No paid API key is required. Dependencies and raw files are bounded; no large omics or pretrained-weight download is needed. The CLI supports audit, metabolic, train, infer, score, replay, reason and plot separately. Eligible checkpoints live under results/checkpoints; raw source data are under data/raw and excluded from Git. File-level licensing restrictions and uncertainties are retained in data/dataset_decisions.json.

![Held-out reporter predictions](results/figures/observed_predicted.png)

The plot uses the locked final reporter cohort; no titer claim follows. [All figure captions](results/figures/captions.json), [raw final metrics](results/final_metrics.json), [raw predictions](results/final_predictions.csv), [training logs](results/training_logs.json), [software test results](results/software_tests.xml), and [MEMOTE summary](results/memote_summary.json) are reviewable.

Scientific limits include steady state, incomplete regulation, generic model/medium mismatch, uncertain thermodynamics and kinetics, small single-study data, shared batches, publication/assembly selection, missing negative outcomes, historical model curation overlap, possible public-data exposure, extrapolation and no prospective experiments. Typed deterministic reasoning is implemented; an independently validated AI scientist or pathway generator is not. The original three-source disagreement question needs aligned independent production/flux/pathway evidence before it can be tested.
