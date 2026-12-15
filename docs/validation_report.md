# Executed validation report

This is a completed first computational benchmark, with later scientific objectives explicitly incomplete. It does not establish the original disagreement hypothesis, a complete digital cell, biological discovery or experimentally validated production design.

| Phase | Status | Evidence / remaining gap |
|---|---|---|
| 0 Inspect and define | Executed | Empty implementation repository; reference/link archives, Python/runtime/storage inspected; config and beginner guide written |
| 1 Audit | Executed for selected reporter task | Raw records acquired, checksummed, audited, grouped manifests frozen; incompatible/unknown resources excluded; lineage/batch/license limitations disclosed |
| 2 Mechanistic baseline | Executed with failed QC and no measured accuracy | FBA, pFBA, selected FVA, envelope, perturbations, blocked reactions, balance and bounded MEMOTE; generic medium and engineered background not matched |
| 3 Eligible training | Executed for reporter only | Three baselines, nested development tuning, calibration, checkpoints, OOF predictions, learning curve; hybrid/titer training ineligible |
| 4 Pathways and reasoning | Partial | Reaction neighborhood and deterministic typed executor/verifier work; independent biochemical route and AI reasoning benchmarks not evaluated |
| 5 Iteration | Executed limited replay | Measured development reporter pool; three-source disagreement and production efficiency not evaluated |
| 6 Freeze and validate | Executed limited retrospective scoring | 38-group locked reporter test, pipeline hashes, comparison, errors, figures; no prospective validation or independent-study test |

Raw data: 289,152 measurements, 576 candidate clone IDs. Selected: 261 clone IDs, 783 repeat time series and 250 distinct promoter combinations from **one study**. The source figure calls library repeats technical. Group counts describe distinct designs; common batches still create dependence. No claim of 783 independent biological experiments is made. Exclusions: 315 strain IDs, with potentially overlapping reasons in data/strain_decisions.csv. Split: 175 development, 37 calibration, 38 final-test groups.

Prediction target is mean within-genotype whole-well GFP slope, 6–12 h, **AU/h**. No OD normalization or fluorescence-to-product conversion occurs. Development errors use five outer group folds with inner tuning. Final-test rows are genotype means. All below error units are AU/h; R² and coverage are dimensionless.

| Model | Development OOF MAE | Final MAE | Final RMSE | Final R² | 80% interval coverage |
|---|---:|---:|---:|---:|---:|
| mean | 52.46 | 49.84 | 64.47 | -0.016 | 78.9% |
| ridge | 38.16 | 38.96 | 58.31 | 0.169 | 76.3% |
| trees | 36.17 | 43.28 | 61.88 | 0.064 | 76.3% |

The tree model was selected before final scoring. Ridge did better on the final cohort; selection is not changed retrospectively. The tree MAE's within-study genotype-bootstrap 95% interval is [30.59, 58.70] AU/h. It overlaps broad uncertainty ranges for the other models; no superiority claim follows. The tree intervals covered 29 of 38 observations, below nominal 80%, and have mean width 118.20 AU/h. This small cohort cannot establish reliable calibration under future shifts. Full bias, correlation and widths are in final_metrics.json. Largest final errors are in representative_failures.csv; these cases are reported, not removed.

The mean predictor is a no-genotype ablation; ridge versus trees compares additive effects and a nonlinear ensemble. No mechanistic-hybrid or pathway-evidence ablation is eligible. No additional model or window was selected after viewing final outcomes. Final labels were opened once by the controlled scorer; see test_access.json. They are now an accessed retrospective cohort, not an untouched future test.

Mechanistic model: 3493 reactions, 2220 metabolites, 909 genes. Supplied glucose uptake bound is 1 mmol/gDW/h. Growth objective = 0.09469406 1/h. FBA max |Sv| = 9.47e-08, near the 1e−7 numerical tolerance; pFBA has comparable residuals. These are numerical consistency results, not measured growth accuracy. No-uptake model growth is zero. The model contains 837 blocked reactions in this medium. 1518 reactions have reported elemental/charge discrepancy with pseudoreactions included; 62 reactions are unassessable because formulas cannot be parsed. Proton conventions, legacy reconstruction and artificial boundary/biomass reactions need curation; no automatic chemical repair or blanket pass was applied.

MEMOTE bounded run: 139 skipped, 13 passed, 12 failed (aggregated MEMOTE records; pytest parameter-case counts may differ). It checked only selected basic, charge/mass balance and energy-cycle tests. A broader basic/consistency run was interrupted after expensive global consistency analysis stalled; its partial log remains and is not a completed pass. Bounded test details and failures are retained. The separate name-based ATP-maintenance screen found no uniquely matching reaction, so that part is not assessable; absence of hits is not absence of cycles. See memote_summary.json and memote_bounded.json.gz for the implemented energy screens. Even a clean energy screen would not establish all-cycle absence or biological accuracy.

Measured-pool replay: 175 development genotypes, 10 matched seeds per strategy, 10 identical initial queries plus 20 acquisitions per seed. Results in AU/h:

| Strategy | Mean best queried outcome | SD across seeds | Mean restricted-pool regret |
|---|---:|---:|---:|
| predicted_mean | 303.94 | 10.94 | 5.18 |
| random | 282.49 | 19.71 | 26.62 |
| uncertainty_ucb | 300.31 | 20.08 | 8.80 |

Uncertainty UCB did not outperform predicted-mean selection in this run. Shared pools and algorithmic seeds are not independent biological samples. The data cover published assembled designs, so neither policy is evaluated on failed/unobserved candidates. Tree uncertainty is heuristic, and this is not the three-source disagreement hypothesis test.

Software correctness: [software_tests.xml](../results/software_tests.xml). Model consistency: failed/qualified as above. Retrospective experimental validation: reporter target only, one source study. Prospective physical validation: not performed. Deterministic reasoning smoke benchmark completed three allowlisted numerical tasks; there are no independent raters, biological reasoning performance scores, retrieval relevance labels or LLM claims.

Figures and source captions are in [results/figures](../results/figures/captions.json): split composition, observed/predicted, residuals, baseline comparison, intervals, learning curve, production envelope, sensitivity and replay. Every quantitative figure is drawn from saved results by bioforge/figures.py. Pathway neighborhood plot is generated separately from saved pathway.json. No unfinished learning or training curve is fabricated.

Remaining blockers: sufficiently large aligned production measurements; mapping from promoter perturbation to enzyme/flux constraints; clone-specific model/medium compatibility and curation; independent-study data; condition-matched thermodynamic/enzyme support; independent claim/route judgments; prospective experiments. No paid service, laboratory experiment or new biological observation was used. Current artifacts should not be promoted as a fully completed research programme.

Additional explicit energy screen: all 166 model boundary reactions were closed, then a temporary cytoplasmic ATP hydrolysis objective was maximized using exact ATP/ADP/water/proton/phosphate names. Maximum flux = 0.0 mmol/gDW/h, solver optimal. This selected screen passed; other cofactors and compartments remain unassessed. MEMOTE's parameterized energy checks were skipped for missing mappings, not passed.

Software-only post-scoring correction: Windows CSV newline translation made the inference rerun byte-text comparison fail. Original training source is preserved in results/frozen_source_v1 and its digest matches the frozen training hash. The registered runtime patch changes only hash compatibility checks and idempotent output comparison. Checkpoint predictions match saved values within 2.85e-14 AU/h, with original prediction bytes, model weights, calibration, model selection and final scoring ledger unchanged. Exact source hashes and rationale are in results/runtime_compatibility.json; a regression test exercises rerun without altering artifacts. No test-outcome-driven scientific changes or retraining occurred.
