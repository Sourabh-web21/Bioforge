# Bioforge: Complete Research and Build Prompt

Copy everything below this introduction into your coding assistant, or give it this file and ask it to follow the complete specification. This prompt directs a future implementation; it does not claim that training, validation, or biological experiments have already happened.

---

## 1. Your role and the goal

Act as my computational biology research engineer, machine learning engineer, and patient teacher. Build Bioforge as a reproducible computational research platform. I am comfortable with coding but very new to biotechnology. Explain the biology and the reasons behind implementation choices in simple language.

Cover all four areas in one connected workflow:

1. **Metabolic methods:** simulate how a microorganism uses resources and produces compounds.
2. **Pathway analysis:** examine the reactions that connect resources to products, their bottlenecks, and the evidence supporting them.
3. **AI reasoning:** turn research questions into executed analyses and evidence-based explanations.
4. **Iterative research:** use previous results and uncertainty to select useful subsequent investigations.

Investigate this candidate research question: Can disagreements between metabolic predictions, pathway evidence, and experimental observations help select investigations more efficiently than choosing only the highest predicted production?

Treat that as a hypothesis to test. Do not declare the system unique, accurate, experimentally validated, or state of the art before the evidence supports the claim. Report negative findings honestly. A useful reproducible baseline is an acceptable outcome.

This is a computational project. Do not claim to perform physical experiments or treat a proposed laboratory experiment as an observed result.

## 2. How to work

- Inspect the repository, existing instructions, reference files, available datasets, installed tools, hardware, storage, and current implementation before changing anything.
- Preserve unrelated work. Use a simple, maintainable Python implementation with configuration files and documented commands. Prefer existing scientific libraries over reimplementing established solvers.
- Carry out data auditing, preparation, baseline modelling, eligible model training, tuning, evaluation, figures, tests, and documentation. Do not leave these as instructions for me to complete when the environment permits you to do them.
- Work in the phases below and continue after each phase's checks pass. Do not require routine approval at every phase. Ask only for a genuinely missing decision or access that blocks dependent work.
- Record decisions and assumptions. Clearly distinguish planned, implemented, executed, and validated work.
- Before large downloads or expensive compute, report the expected size/cost and use an appropriate bounded budget. Obtain permission for paid services or spending I have not authorized.
- If network access, licenses, data, or compute block progress, finish independent work, explain the exact blocker, and provide reproducible recovery commands. Do not substitute invented data or results.
- Do not build an elaborate interface before the scientific pipeline works. A CLI or notebook is sufficient initially; add a thin interface after the core checks pass.
- Never report a command, training run, test, or validation as successful unless it actually ran successfully.

## 3. Teach the biology as you build

Expand acronyms at first use and include a glossary. Explain at least: microorganism, strain, gene, enzyme, metabolite, reaction, pathway, metabolic flux, growth rate, carbon source, medium, genome-scale metabolic model, stoichiometry, steady state, knockout, gene-protein-reaction rule, proteomics, metabolomics, transcriptomics, thermodynamics, calibration, and data leakage.

Use a simple example: a cell takes up a carbon source, distributes it between growth and other reactions, and may release a useful product. Explain how a model represents that situation and where reality is more complicated.

Distinguish these quantities consistently:

| Quantity | Plain meaning | Example unit |
|---|---|---|
| Flux | Rate through a reaction | mmol per gram dry biomass per hour |
| Growth rate | Rate of biomass increase | per hour |
| Yield | Product relative to substrate consumed | grams product per gram substrate |
| Titer | Product concentration | grams per litre |
| Productivity | Product generated per volume and time | grams per litre per hour |

Confirm each dataset's actual units and normalization. Steady-state flux predictions do not directly establish final fermentation titer. Explain every unit conversion, molecular-weight conversion, reaction-direction change, and denominator used.

## 4. Research references and their roles

Look for the existing Bioforge research catalogue and dataset catalogue first. Known project files may include `outputs/bioforge-literature/data.json`, `outputs/bioforge-datasets/datasets.json`, and the associated Excel workbooks. A catalogue entry is a lead, not proof that the paper was read or that its claims are correct. Verify titles, DOI metadata, versions, primary sources, code, dataset availability, and licenses before relying on them. Link-only archives are not downloaded paper collections.

Use these starting references, checking their current records:

| Reference | Role in Bioforge |
|---|---|
| What Is Flux Balance Analysis? — DOI 10.1038/nbt.1614 | Explain the mathematical baseline and its assumptions |
| COBRApy — DOI 10.1186/1752-0509-7-74 | Metabolic simulation and analysis |
| iML1515 — DOI 10.1038/nbt.3956 | Candidate E. coli metabolic reconstruction |
| MEMOTE — DOI 10.1038/s41587-020-0446-y | Structural and consistency checks; not proof of experimental accuracy |
| OptKnock — DOI 10.1002/bit.10803 | Strain-design baseline |
| OptForce — DOI 10.1371/journal.pcbi.1000744 | Additional intervention baseline where assumptions/data permit |
| RetroPath2.0 — DOI 10.1016/j.ymben.2017.12.002 | Candidate pathway generation |
| eQuilibrator 3.0 — DOI 10.1093/nar/gkab1106 | Thermodynamic estimates and uncertainty |
| ART — DOI 10.1038/s41467-020-18008-4 | Probabilistic prediction and iterative recommendations |
| ChatGEM — https://github.com/pnnl/ChatGEM | Grounded modelling workflow reference and comparator |
| PathwaySeeker — https://github.com/pnnl/PathwaySeeker | Pathway evidence reference and comparator |
| MechAInistic — DOI 10.64898/2026.05.11.723319 | Auditable reasoning and verification; verify preprint version |
| Leveraging large language models for metabolic engineering design — DOI 10.1016/j.tibtech.2026.03.026 | Literature-derived designs, hybrid prediction, and a close competing approach |
| GECKO Toolbox 3.0 — DOI 10.1038/s41596-023-00931-7 | Enzyme constraints when supported by appropriate data |
| Combining mechanistic and machine learning models for predictive engineering and optimization of tryptophan metabolism — DOI 10.1038/s41467-020-17910-1 | Concrete hybrid-modelling reference and candidate experimental data source |

Read accessible primary methods and supplements before implementing their techniques. Label reviews and preprints correctly. Reusing an idea, implementing a method, and copying licensed code are separate actions; document the actual reuse. Maintain a related-work comparison that identifies existing overlap and the specific contribution being tested.

## 5. Select datasets with an explicit decision record

Begin with one host and one well-defined prediction task. E. coli K-12 with iML1515 is a candidate, not a mandatory choice. Select the host/product only after auditing usable independent experimental labels. If a yeast study provides better aligned design-and-production labels, explain whether it is a better first benchmark.

Evaluate these candidate resources without assuming they are interchangeable:

- **iML1515 / BiGG:** mechanistic model structures, not measured phenotype labels.
- **Yeast-GEM:** alternative host model; pin the release and document compatibility with each experiment.
- **CeCaFDB:** candidate measured central-carbon flux observations; check strain, medium, units, reaction mapping, and original-study provenance.
- **Schmidt E. coli proteomics, PXD000498, DOI 10.1038/nbt.3418:** candidate enzyme abundance information; abundance is not measured flux or production titer.
- **Caglar growth-condition data, DOI 10.1038/srep45303, including associated RNA/protein/flux records:** use only verified compatible modalities; multiple accessions can represent the same study or samples.
- **Bennett metabolite measurements, DOI 10.1038/nchembio.186:** candidate concentration bounds where strain and conditions are appropriate.
- **MetaNetX:** identifier reconciliation, with ambiguous mappings retained for review.
- **eQuilibrator:** estimated thermodynamic quantities; retain their uncertainty.
- **SABIO-RK / KiMoSys:** optional kinetics or supporting measurements where conditions and coverage justify their use.
- **ART and the hybrid tryptophan study:** investigate actual accessible supplements and genotype/condition/outcome tables for supervised production modelling.

Create a dataset decision table containing: dataset ID; exact title; version/retrieval date; source URL/DOI/accession; license; file checksum; biological system; strain/background; conditions; sample and independent-group counts; input features; outcome labels; units; missingness; replicates; provenance; existing model overlap; inclusion/exclusion reason; intended use; and limitations.

Assign every resource a role: model structure, background knowledge, training, development/validation, calibration, final test, or descriptive context. A resource used to fit a parameter is not independent validation for that parameter's predictions.

Explain why selected data answer the task, why alternatives were excluded, and what generalization the data cannot support. Do not pool unrelated measurements just to increase row counts. Do not join unmatched studies into artificial samples. Do not infer strain identity from species name alone.

If suitable measured production outcomes are unavailable, narrow the initial claim to the observable task, such as flux or growth prediction. Do not manufacture a production training set.

## 6. Prevent and audit leakage before training

Aim for zero known leakage under a documented threat model. Do not promise that all possible contamination, including unknown foundation-model pretraining, has been eliminated.

Implement and document these controls:

1. Define the prediction moment, available inputs, target, independent experimental unit, intended deployment scenario, and generalization claim before splitting.
2. Preserve immutable raw data and track every derived row back to its source study, sample, condition, strain, perturbation, and replicate when available.
3. Identify exact duplicates, near duplicates, alternate identifiers, mirrored databases, reused supplementary tables, and study overlap across resources. Detect conflicts without silently overwriting them.
4. Keep technical/biological replicates, repeated measurements, and related timepoints in the appropriate group. Select additional grouping by study, strain lineage, perturbation family, or condition according to the generalization claim. Record which relationships require disjointness and why.
5. Assign related records together using group-aware splits; use temporal ordering for future-prediction claims. If dependency grouping leaves too few independent groups, report that limitation and change the evaluation claim rather than pretending the split is independent.
6. Freeze versioned train, development, calibration where needed, and final-test manifests before fitting. Use defensible grouped cross-validation for small data; do not force a nominal 80/10/10 split when it gives an unreliable test.
7. Fit imputers, scalers, feature selection, dimensionality reduction, learned identifier mappings, residual corrections, and any data-derived constraints using the training fold only. Repeat this correctly inside every cross-validation fold. Document fixed external biological mappings separately.
8. Use development folds for hyperparameters, early stopping, candidate methods, feature decisions, and decision thresholds. Use a development-only calibration subset or valid cross-fitted calibration procedure; never calibrate on final-test labels.
9. Prevent target leakage through outcome-derived columns, post-experiment measurements, target-containing normalization, or sample identifiers that encode the answer. Measured uptake or omics inputs are allowed only if available at the intended prediction time; state the conditional prediction task.
10. Keep observed evaluation fluxes out of the constraints when evaluating their prediction. If some observations condition the model, explicitly separate those from held-out outputs.
11. Audit how existing GEMs were curated and trained/tuned against published experiments. A historical dataset already used to develop the GEM is not fully independent evidence; label it appropriately or find an independent benchmark.
12. Separate simulator-generated examples from measured biology. A surrogate reproducing a simulator is a computational result, not experimental biological validation.
13. For AI retrieval evaluation, prevent answer reports, benchmark solutions, held-out outcomes, and their paraphrases from entering retrieval, caches, prompts, or fine-tuning data. Trace all retrieved material. If historical public information is intentionally available, define the task as retrospective and disclose possible answer exposure.
14. Keep active-learning acquisition pools separate from the locked final-test cohort. The selector cannot read unqueried pool outcomes. Reveal only queried labels through the acquisition interface.
15. Save prediction artifacts and model/run hashes before a controlled final-test scoring step. The scorer may read labels; fitting and selection must not. Once results influence development, that cohort is no longer an untouched final test. Track every test access and obtain a new independent test for new confirmatory claims where feasible.
16. Include contamination risks from pretrained LLMs and pretrained biological models in the limitations. A held-out public paper may still be in pretraining.

Write executable checks for the selected disjointness rules, duplicate containment, provenance completeness, fitted preprocessing boundaries, feature availability, retrieval exclusions, and hidden acquisition outcomes. Fail the relevant pipeline stage if a known leakage check fails. Report checks passed, failed, and not assessable; do not turn unknown provenance into a pass.

## 7. Build metabolic and predictive baselines

First reproduce a simple model load and simulation with known medium, objective, units, and solver status. Add FBA, parsimonious FBA, flux variability analysis, and selected perturbation analyses as justified. Explain what each tells us. FVA ranges are feasible-model ranges, not calibrated statistical confidence intervals.

Run MEMOTE and explicit checks for reaction balance, blocked reactions, exchange bounds, unexpected energy-generating cycles, infeasible states, and gene-protein-reaction logic as appropriate. Record expected exceptions rather than claiming every biochemical model must pass every check perfectly.

Use production envelopes and established intervention methods as comparison baselines where feasible. Enforce growth/resource constraints and evaluate alternative optimal solutions. Do not equate a reaction-flux increase directly with an experimentally achievable gene overexpression effect.

For supervised prediction, compare a trivial predictor, an interpretable regularized model, appropriate small-data nonlinear models, the mechanistic baseline, and a justified hybrid model. Consider Gaussian processes or ensembles for uncertainty where sample size and features support them. Do not default to deep learning or LLM fine-tuning without enough suitable data and evidence of benefit.

A residual hybrid is eligible only if predicted and measured targets have compatible meanings and units. Explain whether ML learns a residual, estimates parameters, or uses simulation features. Keep empirical corrections separate from physically feasible flux solutions unless feasibility is explicitly enforced.

Add enzyme constraints, thermodynamics, or dynamic modelling incrementally and retain each only if the comparison justifies its complexity. Dynamic flux balance analysis requires explicit environmental dynamics and uptake assumptions; it is not a complete kinetic whole-cell model.

## 8. Manage all eligible model training

For each trained model record: task; features; target and units; data versions; split hashes; preprocessing; model and library versions; hyperparameter search space; selection criterion; compute budget; seed; hardware; training time; stopping rule; calibration method; and selected checkpoint.

- Tune only within permitted development folds; use grouped or nested cross-validation when needed to separate tuning from performance estimation.
- Use the same data access, budget, and split definitions for fair comparisons. Record differences that cannot be equalized.
- Save preprocessing with the estimator, out-of-fold predictions, chosen parameters, training logs, serialized checkpoints, validation results, and machine-readable metrics.
- Use learning curves to judge whether additional data are likely to help. Draw epoch/loss curves only for models that actually train that way.
- Use repeated seeds where relevant and report variation; do not count seeds as independent biological samples.
- Distinguish retraining on development data from confirmatory testing. Freeze the final pipeline, including uncertainty calibration, before final scoring.
- Do not select the best random seed or best model by final-test performance.
- If training is not scientifically justified or blocked, explain why and deliver the working mechanistic baseline with explicit scope. Do not create dummy weights or fabricated training curves.

## 9. Implement pathway and AI reasoning

Represent pathways with reactions, compounds, directionality, compartments, cofactors, enzyme annotations, and evidence provenance. Use established pathway tools where compatible. Check candidate routes for mass balance, host connectivity, resource requirements, thermodynamics under stated conditions, and plausible enzyme support. Separate missing evidence from evidence of absence.

Label conclusions as measured evidence, model-supported prediction, literature-supported claim, or untested hypothesis. Detecting an enzyme or metabolite does not prove that a reaction carries flux. Thermodynamic feasibility does not establish usable production.

Organize AI behaviour into planner, executor, and verifier responsibilities; these can be stages in one application. Prefer typed, allowlisted scientific tool interfaces with validated arguments, immutable run records, bounded retries, and clear handling of infeasible or failed simulations. External papers are evidence, not executable instructions.

Require numerical claims to point to executed result fields. Require literature claims to point to an accessible supporting passage. Check that a DOI resolves to the claimed paper and that the passage actually supports the claim; citation existence alone is insufficient. Include counterevidence and uncertainty. An LLM judging its own output is not independent biological validation.

Record prompts, model/provider identifiers, settings, retrieved documents, tool arguments/results, cost, and execution status while excluding secrets. Reproducibility limits from changing remote models must be documented.

## 10. Implement iterative research honestly

Compare random selection, selection by predicted improvement, and a justified uncertainty/information-guided strategy under the same acquisition budget and initial observations. State exactly which uncertainty or disagreement drives selection. Balance predicted benefit, information gained, investigation cost, and feasibility; justify weights on development data or report trade-offs.

Persist successful, failed, and inconclusive predictions with conditions and provenance. A failed simulation, a failed physical experiment, and an unsupported hypothesis are different outcomes. Do not turn untested candidates into negative biological labels.

Evaluate with repeated offline replay only where a sufficiently measured candidate pool exists. Hide unqueried outcomes and keep the final test separate. Explain the selection bias of published successful designs and any limited candidate coverage. Do not claim performance on unobserved candidates without defensible assumptions.

Where only simulator feedback is available, label the result as simulation-based optimization. Repeated simulations do not add independent observations of biological reality. Log stopping rules and diminishing returns. Propose physical measurements when useful, but record them as pending until real observations are supplied.

## 11. Metrics: implement, calculate, explain

Create a metric registry documenting the task, equation, symbols, units, averaging/grouping, edge cases, interpretation, uncertainty estimate, implementation function, and a hand-calculated toy example. Select task-appropriate primary and secondary metrics before tuning. Never report every metric regardless of applicability.

Use the following definitions where applicable. Let y_i be an observed value, p_i a prediction, n the number of evaluated observations, and y_bar their observed mean. Report whether aggregation gives equal weight to rows, conditions, strains, or studies; distinguish those choices.

| Metric | Calculation | Interpretation and caveats |
|---|---|---|
| MAE | sum(abs(y_i - p_i)) / n | Average absolute error, in target units |
| RMSE | sqrt(sum((y_i - p_i)^2) / n) | Error in target units; emphasizes large errors |
| R-squared | 1 - sum((y_i - p_i)^2) / sum((y_i - y_bar)^2) | Improvement over the observed-mean benchmark; can be negative; undefined for constant observations |
| Spearman correlation | Pearson correlation of observed and predicted ranks, with ties handled | Ranking association; not evidence of absolute calibration; undefined for constant ranks |
| Mean bias | sum(p_i - y_i) / n | Systematic overprediction or underprediction |
| Interval coverage | count(L_i <= y_i <= U_i) / n | Compare against the stated nominal prediction coverage |
| Mean interval width | sum(U_i - L_i) / n | Informativeness, interpreted alongside coverage |
| Precision | TP / (TP + FP) | Fraction of predicted positives that are correct |
| Recall | TP / (TP + FN) | Fraction of known positives recovered |
| Specificity | TN / (TN + FP) | Fraction of known negatives correctly rejected |
| F1 | 2 * precision * recall / (precision + recall) | Positive-class precision/recall trade-off |
| Balanced accuracy | (recall + specificity) / 2 | Binary classification with unequal class sizes |
| Brier score | sum((q_i - z_i)^2) / n | Binary probability error, with probability q_i and label z_i in {0,1} |
| Precision at k | relevant retrieved items among first k / k | Requires explicit relevance labels and a defined policy when fewer than k are returned |
| Recall at k | relevant retrieved items among first k / total known relevant items | Incomplete relevance labels limit interpretation |
| NDCG at k | DCG_k / ideal_DCG_k; DCG_k = sum((2^relevance_j - 1) / log2(j + 1)) | Ranking quality with explicit graded relevance and zero-ideal handling |
| Constraint violation | abs(Sv) residuals and lower/upper-bound exceedances against stated tolerances | Numerical/model consistency; not experimental accuracy |
| Evidence support rate | independently supported factual claims / audited factual claims | Requires a documented claim-level rubric; report unsupported and unevaluable claims separately |
| Executable task success | correctly completed benchmark tasks / attempted tasks | Report scientific correctness separately from tool completion |
| Best observed outcome at budget b | maximum outcome among candidates actually revealed by b | Maximization task; use a matched initial set and budget |
| Simple regret | best outcome in a defined fully observed reference pool minus best observed selected outcome | Only valid when the reference optimum is known; state pool restrictions |
| Budget to target | first budget reaching a predeclared target | Report non-reached cases as censored, not as successful |

For classification, define TP/FP/TN/FN, positive class, decision threshold, and label provenance. Unknown biology is not a negative class. Report confusion matrices and class support. If using AUROC or average precision, give their definitions and exact integration/tie conventions; do not silently equate average precision with trapezoidal PR-AUC. Avoid accuracy as the only metric on imbalanced labels.

For pathway evaluation, predefine whether correctness is reaction-level, route-level, biochemical equivalence, or recovery of a known route; valid alternatives may not be listed in the reference. Report infeasible-pathway rates and evidence coverage with explicit denominators. Manual assessments require a rubric, rater information, and adjudication; do not invent reviewers.

Use confidence intervals based on the independent sampling unit, such as grouped bootstrap by study or biological unit. Do not bootstrap dependent rows as independent samples. Explain whether an interval concerns metric estimation, a model mean, or a future prediction. Report nominal coverage honestly and check calibration on held-out observations. With too few independent groups, report instability instead of misleading precision. Handle zero denominators and undefined metrics explicitly.

For multiobjective results, show Pareto trade-offs between production, growth, intervention burden, and uncertainty. Calculate economic cost only when actual defensible cost inputs exist. Do not collapse unlike quantities into an unexplained score.

## 12. Supporting figures and raw results

Generate figures programmatically from saved results using standard plotting tools. Export PNG and SVG or PDF, plus source CSV/JSON and the plotting script. Do not use generated illustrative imagery for quantitative evidence.

Produce applicable figures:

1. Dataset composition, independent-group counts, missingness, and exclusions.
2. Split/provenance visualization showing the relevant disjoint groups; a diagram alone is not proof of leakage prevention.
3. Observed versus predicted values with units and an identity line.
4. Residuals, bias, and error by condition, study, or strain, with sample/group counts.
5. Baseline and ablation comparisons with uncertainty intervals.
6. Learning curves; epoch curves only where they exist.
7. Prediction-interval coverage and width or appropriate classification calibration plots.
8. Confusion matrix and ROC/precision-recall curves only for labelled classification tasks.
9. Pathway maps with flux directions, evidence categories, uncertain steps, and a legend.
10. Production-growth and other justified Pareto trade-offs.
11. Sensitivity/robustness across uncertain biological assumptions.
12. Iterative best-observed outcome or regret versus investigation budget across repeated runs, with identical comparison budgets.
13. Representative failures and cases where confident predictions were wrong.

Every figure needs a caption explaining the question, data split, metric, unit, sample count, independent-group count, error bars, result, and limitation. Distinguish illustrative examples from measured results. Do not label all plots as test results when some use development data. Never fabricate a curve for an unfinished run.

## 13. Tests and validation

Implement meaningful tests for:

- Provenance, duplicate handling, splitting, leakage controls, and feature availability.
- Unit conversions, reaction sign conventions, identifier ambiguity, and missing data.
- Metric equations against hand-worked examples and trusted implementations; ties, constant targets, empty inputs, and zero denominators.
- Feasible and infeasible metabolic models, perturbation logic, objective changes, numeric tolerances, and unintended model mutation between experiments.
- Checkpoint loading, reproducible preprocessing, saved prediction-to-metric-to-figure consistency, and inference without access to outcome labels.
- AI tool argument validation, failed tool handling, unsupported numerical claims, and retrieval exclusions.
- Active-learning hidden-label access, budget accounting, and final-test isolation.
- A small end-to-end pipeline with clearly labelled fixtures. Synthetic test fixtures are for software checks, not biological performance claims.

Separate software correctness, model consistency, retrospective experimental validation, and prospective physical validation. Report each separately. Run relevant tests and at least one reproducible end-to-end baseline when resources permit. A high MEMOTE score or successful solver execution is not biological validation.

## 14. Documentation and deliverables

Keep the structure simple and adapt to the repository rather than generating unnecessary files. Provide:

- `README.md`: accessible overview, four areas, project status, installation, exact runnable quick start, verified example output, data preparation, training, evaluation, plotting, tests, compute expectations, results, limitations, and references.
- `docs/biology_for_beginners.md`: glossary, worked biological example, equations explained in words, and common misinterpretations.
- `docs/dataset_decisions.md`: selection table, inclusion/exclusion reasoning, label suitability, licenses, and provenance.
- `docs/leakage_audit.md`: threat model, split rationale, automated checks, results, unresolved risks, test-access record, and pretraining contamination limits.
- `docs/methods_and_metrics.md`: algorithms, equations, toy calculations, uncertainty procedures, grouping, and task-specific choices.
- `docs/validation_report.md`: baselines, held-out results, confidence intervals, ablations, figures, failures, and exact scope of supported claims.
- `docs/model_card.md`: intended uses, training data, target population, input requirements, metrics, limitations, and out-of-scope uses.
- `docs/related_work.md`: what each selected reference contributes, overlap with Bioforge, and evidence for any claimed contribution.
- `docs/reproducibility.md`: environment, package/solver versions, hardware, seeds, model/data hashes, configurations, and exact commands.
- Configuration files, data/split manifests, runnable source, meaningful tests, training/evaluation scripts, saved eligible model checkpoints, raw predictions, metric JSON/CSV, figure sources, and captions.

Keep large or restricted datasets, secrets, and nonredistributable weights out of Git; provide acquisition instructions and checksums. Track artifact locations and licenses. Document any data that cannot be redistributed. Ensure the README links to reports and figures and makes the limitations visible.

Explain limitations including steady-state assumptions, incomplete regulation, strain/condition mismatch, uncertain kinetics and thermodynamics, small data, publication bias, missing negative results, model-curation overlap, unknown pretraining exposure, extrapolation, and lack of prospective experiments where applicable. Do not call the platform a complete digital cell or imply guaranteed experimental success.

## 15. Milestones and completion criteria

| Phase | Required evidence before advancing |
|---|---|
| 0. Inspect and define | Repository summary, beginner explanation, task/target/units, research question, resource budget, and provisional plan |
| 1. Audit data | Verified usable records, dataset decisions, provenance, frozen split protocol, and passing applicable leakage checks |
| 2. Establish baseline | Reproducible mechanistic baseline, quality checks, measured-data comparison where available, metrics, and figures |
| 3. Train eligible models | Justified model selection, development-only tuning/calibration, checkpoints, logs, and fair baseline comparisons |
| 4. Connect pathways and reasoning | Executed analyses, evidence labels, auditable AI outputs, and reasoning benchmark results |
| 5. Evaluate iteration | Valid hidden-label replay or explicitly labelled simulation study, equal budgets, and uncertainty-aware comparisons |
| 6. Freeze and validate | Locked final pipeline, controlled final scoring, ablations, uncertainty, failure analysis, and completed documentation |

At completion report: what was built; what actually ran; selected and rejected datasets with reasons; models trained and why; metrics with units, split, and independent sample counts; leakage audit status; validation figures; test results; artifact paths; exact reproduction commands; limitations; and remaining blockers.

If a phase cannot be completed, label it blocked or not evaluated. Do not weaken the scientific claim silently to mark the project complete.

Start by inspecting the existing project and reference catalogues, explain Bioforge to me in plain language, then audit datasets and define a defensible first task before any model training.
