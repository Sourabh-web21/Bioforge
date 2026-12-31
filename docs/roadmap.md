# Bioforge development and research roadmap

**Version 2.1 · 2026-12-31**

This roadmap is the current plan for evolving Bioforge. The [progress tracker](progress.md) records active work, completed work, evidence, decisions, blockers and changes to the plan. The [original research specification](../outputs/Bioforge_Master_Build_Prompt.md) remains the reference for the scientific objectives, and the [executed validation report](validation_report.md) describes the first benchmark.

## 1. Final goal

Build a reproducible computational platform that helps a researcher choose and engineer an industrial microorganism to produce a target compound, predict its performance under specified conditions, and prioritize subsequent experimental investigations using biological knowledge and measured evidence.

For a supported organism, product and task, the intended workflow is as follows.

1. Accept a target compound, candidate host, genetic design, cultivation constraints and a production objective.
2. Retrieve the relevant strain, genome, metabolic reconstruction, pathway and experimental evidence with provenance.
3. Calculate feasible reaction rates, growth and production trade-offs using mathematical models.
4. Estimate experimentally measurable outcomes with machine learning, including prediction uncertainty and applicability limits.
5. Assess feasible alternative pathways and candidate genetic designs, showing the evidence and trade-offs governing each candidate.
6. Recommend investigations with a stated objective, budget and rationale, then incorporate independently supplied experimental results.
7. Record the inputs, calculations, sources, model versions, predictions and outcomes in an auditable research notebook, accessible through the application.
8. Extend this workflow to other supported organisms and products once compatible data and model evidence justify expansion. Rank hosts within defensible, comparable conditions.

### Scientific research question

Evaluate the original project hypothesis that disagreement among mechanistic predictions, pathway evidence and experimental observations can improve investigation selection relative to choosing candidates with the highest predicted production alone. Define a measurable disagreement method, preregister the comparison, use equal budgets, and report the observed effect with its uncertainty. A negative or inconclusive result is a valid outcome of the research.

### Target outcome and validation levels

Bioforge should ultimately support measured production outcomes such as titer (g/L), yield (g product/g substrate), and volumetric productivity (g/L/h), subject to the availability of appropriate labels. Growth, flux and reporter signals have their own tasks and units. Experimental validation must establish what each prediction means and in which conditions it applies.

| Level | What has to be demonstrated |
|---|---|
| Reproducible software | A documented end-to-end execution with tests, versioned inputs, deterministic or logged configurations and inspectable results. |
| Numerical model consistency | Solver status, constraint residuals, relevant mass/charge balance and model quality findings, with explicit limitations. |
| Retrospective biological validity | Held-out measured outcomes, comparable baselines and uncertainty on a clearly defined task and population. |
| Independent-study validity | Evaluation on new studies or genuinely independent biological conditions, as appropriate to the stated generalization claim. |
| Prospective experimental validity | Newly obtained, independently measured outcomes compared with predictions frozen in advance. This depends on suitable experimental collaboration or supplied outcomes. |

These levels are tracked individually in the [progress tracker](progress.md). A successful run, a downloaded dataset or a software test alone establishes only the corresponding type of progress.

## 2. Implementation principles

The current release prioritizes one measured production task, E. coli limonene. Retain the existing S. cerevisiae simulator and reporter workflow and the P. putida simulation reference. A second organism with evaluated production predictions is a stretch goal dependent on suitable measured data. Expansion beyond these three organisms is deferred. Cross-host rankings require a common product and comparable conditions. This scope follows the user's December 30 direction and governs M3–M8 sequencing.

- Prioritize the data and scientific question. Select tasks with defensible independent measurements before choosing algorithms or adding features.
- Reuse the current Python, COBRApy, GLPK and scikit-learn implementations where they are suitable. Extend the existing workbench and scientific tooling as the underlying capabilities mature.
- Maintain the tested Python 3.14 series with UV and the versioned `uv.lock`. The original pinned library versions are preserved in the initial UV lock. Record compatibility checks for intentional dependency or interpreter updates, especially for archived model inference.
- Establish simple mathematical and statistical baselines before adding hybrid models, neural networks, graph models, surrogate models or additional biological constraints. Evaluate each addition for a specific benefit.
- Keep biological quantities and evidence sources explicit. Biomass growth, glucose uptake, intracellular flux, product export, measured concentration and fluorescence are distinct quantities. Align units, conditions and strain identifiers before comparing them.
- Keep original raw records, licenses, hashes and provenance. Use versioned derived datasets, group-aware splits, separate calibration and controlled final scoring. Preserve access history and prior result artifacts. A cohort used for development or already scored has a documented access history.
- Use independent evaluation when comparing studies, organisms, pathways or claims. Report failures, unknowns, negative results, feasibility and uncertainty with their actual evidence.
- Prefer targeted, useful data acquisition over bulk volume alone. Acquire larger datasets and use heavier compute when justified by an identified milestone and its resource needs. Record expected usage, execution time and cost. The existing project uses CPU-based local tools, and paid services require authorization.
- Add modules and dependencies to solve an identified need. A blocked research task can remain open while compatible independent work progresses.

## 3. Architecture and workstreams

```mermaid
flowchart TD
    A[Provenance-aware biological data] --> B[Organism and model registry]
    A --> C[Measured phenotype datasets]
    B --> D[Mechanistic simulation and quality checks]
    C --> E[Statistical and ML baselines]
    D --> F[Hybrid prediction]
    E --> F
    B --> G[Pathway evidence and feasibility]
    F --> H[Candidate assessment and experiment selection]
    G --> H
    H --> I[Researcher and measured feedback]
    I --> A
    J[Grounded reasoning and research workbench] --> D
    J --> F
    J --> G
    J --> H
```

| Workstream | Responsibility | Intended result |
|---|---|---|
| Data and identifiers | Acquisition, audit, consistent schemas, strain and reaction mapping | Traceable datasets suitable for specific modelling tasks |
| Biological modelling | Model loading, medium bounds, gene rules, numerical and biochemical checks | Reusable, organism-specific mathematical simulations |
| ML and hybrid prediction | Baselines, compatible model features, uncertainty, evaluation | Calibrated predictions of defined measured outcomes |
| Pathway and design | Route representations, biological feasibility and evidence | Supported design candidates and pathway comparisons |
| Iterative research | Acquisition policies, hidden-label replay, measured feedback | Budget-aware candidate selection and evidence about its effectiveness |
| Reasoning and application | Typed tools, evidence retrieval, explanations, interface and notebook | Traceable interaction with executed scientific analyses |

## 4. Milestones and acceptance criteria

Follow the dependency order below. The [tracker](progress.md) uses the task IDs in this roadmap. Mark a milestone complete when its stated deliverables are supported by recorded evidence, including negative results where the goal is an evaluation. A narrower outcome remains clearly labelled if the required scientific evidence is unavailable.

### M0. Preserve the first benchmark and establish project management

The current yeast reporter benchmark and the newly acquired data are the starting point. Its saved results provide evidence for a specific historical task.

| Task | Work and deliverable |
|---|---|
| M0.1 | Inventory existing code, tests, documentation, data, training records and user interface. Record the precise scientific scope and historical results. |
| M0.2 | Establish a versioned roadmap, living progress tracker and decision history. Link them from the repository entry point. |
| M0.3 | Restore or create a compatible local scientific environment when execution resumes, verify required raw inputs, and run appropriate regression checks. Record dependency versions, any setup blockers and current test results. |

Completion evidence is the maintained baseline inventory, documented plan and a verified runnable development environment. Historical test results remain identified as historical until rerun.

### M1. Audit the biological data and select the first production benchmark

Completed in the [M0 and M1 completion report](m0_m1_report.md). The candidate comparison selected the publisher-supplied E. coli MG1655-derived marionette limonene concentration dataset, with 81 distinct induction profiles and 540 eligible observations. Selection followed the source, measurement, strain and grouping audit. The originally proposed Oyetunde multi-study candidate remains excluded because the original populated workbook was unavailable and the mirror's measured values could not be verified at the source level. The selected [benchmark protocol](../data/production_v1/protocol.json) and [split manifest](../data/production_v1/split_manifest.json) are frozen for M2–M4.

| Task | Work and deliverable |
|---|---|
| M1.1 | Inventory every acquired file and hash. Confirm source, version and reuse terms. Record primary sources, mirrors, duplicate resources and access failures. The first acquisition pass is recorded. |
| M1.2 | Profile candidate production tables. Identify measured versus estimated or simulated records, outcome definitions, units, available pre-prediction features, missingness, strain and conditions, study IDs, design IDs and repeat structure. Report eligible design and independent-study counts. |
| M1.3 | Verify provenance for the selected workbook and source papers. Investigate outstanding sources when they would fill a demonstrated gap, especially MCF2Chem, compatible measured fluxes and independent-study production measurements. |
| M1.4 | Compare candidate benchmarks by actual outcome quality, usable independent groups, model/strain/medium compatibility, possible leakage and uncertainty. Select a precise host, product or task and permitted input features. Record inclusion and exclusion decisions. |
| M1.5 | Freeze the selected prediction target, units, feature-availability rules, primary metrics, group/split strategy, development/calibration/evaluation protocol and a resource budget. Identify what biological claim is supportable. |

Completion evidence is a machine-readable and human-readable audit with source-level provenance, eligible counts, compatible tasks, and a versioned benchmark protocol. If no source meets the requirements for measured production prediction, record the blocker and use the strongest eligible growth or other phenotype task as an explicitly different intermediate result.

### M2. Build a common data foundation and model registry

Completed in the [M2 foundation report](m2_foundation.md). The selected benchmark is ingested using a typed experiment record and frozen design split. The verified registry covers iML1515, iJN1463 and the archived yeast 7.6 reconstruction. Exact/ambiguous identifier mapping, a split-safe feature and label loader, and a generic model-specific scenario entry point are in place. The parent model's missing engineered limonene pathway and unresolved constraint/measurement mappings now define the M3 research questions.

| Task | Work and deliverable |
|---|---|
| M2.1 | Define a common experiment record containing study/citation, organism taxon and strain/assembly, genetic interventions, medium and culture conditions, product ID, outcome type, original value/unit, standardized value/unit, time, design/replicate identifiers, measurement kind and provenance. Preserve unknowns and audit conversions. |
| M2.2 | Define an organism/model registry with version, assembly, source, license, model checksum, compartment/gene/reaction identifiers, medium, available objectives and documented applicability. |
| M2.3 | Implement targeted mappings using appropriate model IDs, ModelSEED aliases and strain-specific gene identifiers. Track ambiguous or unresolved mappings and preserve original identifiers. |
| M2.4 | Implement ingestion and validation for the benchmark sources, dataset manifests, grouped split reproduction and leakage checks. Save version-specific artifacts outside the archived first benchmark. |
| M2.5 | Generalize only the simulation entry points needed for the selected host and one compatible additional model. Preserve the archived yeast CLI/UI and checkpoint behavior. Test input validation, isolation and deterministic loading. |

Completion evidence is reproducible ingestion of the selected benchmark and model, a documented data dictionary and model registry, data quality and split logs, and relevant regression tests. Supporting a new organism in the registry is tracked separately from validated prediction for that organism.

### M3. Establish the mechanistic baseline for the selected task

Depends on the matched model, experimental conditions and target semantics from M1–M2.

M3 met its earlier scoped computational acceptance criterion with a documented measured-validation gap. On December 31 the user requested full completion without that gap, reopening the broader evidence requirements. M3 is now partial against that expanded target. The [limonene route report](limonene_route.md) records the nine-function stoichiometric extension and conditional calculations, and the [condition audit](m3_condition_audit.md) records the measurement limitations. The [resolution assessment](m3_resolution.md) adds a source-supported reference-strain derivative, an explicit flux-to-assay calculator and exploratory comparisons with two external wild-type growth conditions. Current resolution artifacts are under `results/m3_resolution_v1/run_003`, repeated in `run_004`. The v1 route and condition artifacts remain unchanged.

The December 31 [public evidence search](m3_evidence_search.md) recovered external MG1655 growth records, a measured uptake reference and a related kinetic limonene model. These are candidates for separate compatibility assessment. Exact original-cohort calibration remains unavailable in checked public sources, and the related model's named fitting file is absent from its checked repository history. No transferred calibration or independent-validation claim follows from acquisition alone.

| Task | Work and deliverable |
|---|---|
| M3.1 | Load the published reconstruction and relevant condition-specific medium and objectives. Document mapping of genetic perturbations to model constraints. Quantify unresolved condition assumptions. |
| M3.2 | Execute FBA, parsimonious FBA, flux variability analysis and relevant perturbation, production-envelope and sensitivity calculations. Record solver status, mass-balance residuals, bounds, blocked reactions and model consistency checks, using MEMOTE or equivalent checks when applicable. |
| M3.3 | Compare compatible simulated endpoints with measured growth or flux on held-out experimental data when available. If the benchmark outcome is concentration, determine what additional information or assumptions allow comparison. Retain incompatible endpoints with their own units. |
| M3.4 | Resolve material model issues when supported by source evidence. Establish exact change logs for any curated model version. Evaluate uncertainty across reasonable medium and constraint assumptions. |
| M3.5 | Evaluate additions such as enzyme capacity, thermodynamics, dynamic FBA or intervention optimization (OptKnock/OptForce) only when supported by necessary data and a defined comparison. Keep these as optional enhancements to the baseline. |

Completion evidence is a reproducible mathematical baseline, feasibility and quality report, relevant figures, and an explicit measured-accuracy assessment or documented evaluation gap. Every model change should have an evidence basis and a version.

The user's expanded completion target additionally requires compatible evidence for condition-matched strain/resource constraints, justified design-specific activity mapping, identified biomass/assay inputs, and measured mechanistic production evaluation. The [four-requirement register](../data/m3_resolution_v1/gaps.json) records the remaining inputs and acceptance boundaries. An external parent-growth comparison or synthetic arithmetic check cannot establish original-cohort production accuracy. Negative evaluation results are retained. Optional M3.5 enhancements remain optional. The prior computational completion and its original acceptance criterion remain in the historical record.

Roadmap 1.9 records user-authorized alternative M3 data approaches. The [source assessment](m3_alternatives.md) recovered paired PCAP endpoints but verified exact overlap with all 330 existing ART assay values, separated unrelated FBA substrate/OD cultures, checked unresolved gram-scale assay arithmetic and inspected a related proteomics supplement. A replacement validation study must be separately versioned with compatible strain/units and explicit overlap/access history. No replacement has yet established full M3 production validation. The original benchmark remains fixed.

### M4. Train and evaluate production prediction and hybrid models

Depends on the audited supervised task and compatible mathematical features. Use the same eligible input features, evaluation population and grouped protocol for fair comparisons.

The first data-only production comparison was completed on December 30 and is documented in the [M3–M4 report](m3_m4_report.md). M4.1, M4.3 and M4.4 are complete for mean, ridge and Extra Trees using the frozen M1 task. M4.2 remains ineligible until M3 establishes design-specific mechanistic features with a compatible interpretation. The evaluated final cohort has now been accessed. Subsequent outcome-informed method changes require a new benchmark version and explicit access history.

| Task | Work and deliverable |
|---|---|
| M4.1 | Train a trivial baseline, interpretable regularized model and suitable nonlinear ML baseline. Tune inside development folds. Log feature handling, hyperparameters, groups, compute, seeds and training times. |
| M4.2 | Design a justified hybrid approach, such as using feasible model-derived features in a statistical predictor. Ensure simulation constraints and production labels have compatible interpretation. Evaluate the role of mechanistic features through ablations. |
| M4.3 | Fit and test prediction uncertainty using an appropriate calibration strategy. Report coverage and interval width or other task-appropriate measures. Characterize extrapolation and missing material inputs. |
| M4.4 | Freeze eligible models and checkpoints. Produce blinded prediction artifacts, then run the preregistered comparison on held-out groups or independent studies. Report absolute errors, ranking, bias, uncertainty and representative failures in their correct units. |
| M4.5 | Evaluate a neural, graph or surrogate model if data volume, model structure or repeated solve costs justify the extra complexity. Benchmark accuracy, feasibility and runtime against existing methods and retain gains supported by the comparison. |

Completion evidence is real trained models, saved weights/preprocessing, prediction files, group-aware benchmark metrics, calibration, figures and a model card. Model superiority is an empirical question. A completed comparison may yield a negative result, a model may be ineligible, and a weaker predictor should retain its documented scope.

### M5. Connect pathway analysis and evidence-grounded reasoning

Depends on versioned biological models and the validated meaning of tool outputs. Pathway capability determines which transformations can be assessed and what evidence is available to the reasoning layer.

| Task | Work and deliverable |
|---|---|
| M5.1 | Build a structured reaction/pathway representation with genes, enzymes, compartments, direction, cofactors, fluxes and source evidence. Reuse model-derived pathway records and inspectable equations. |
| M5.2 | Add supported route and intervention candidate analysis. Evaluate host connectivity, stoichiometry, constraints and applicable enzyme/thermodynamic evidence. Compare pathway and design methods where evaluation labels exist. |
| M5.3 | Extend the existing typed executor/verifier to run selected scientific tools and link each numerical claim to executed result fields. Record errors and uncertainty. |
| M5.4 | Implement retrieval and, when justified, LLM-assisted planning over approved scientific tools and evidence sources. Evaluate claim support and retrieval against a defined independent judgment protocol. Record provider/version, tool arguments, citations, execution and costs. |

Completion evidence is structured route analysis, auditable execution, supporting references and an evaluation with clearly defined labels and limitations. Pathway generation and interpretation of results require their own validity checks.

The [M5 completion report](m5_completion.md) records completed computational deliverables for M5.1-M5.4: structured pathway evidence, common-growth-floor route/GPR analysis, typed execution, approved-source retrieval, deterministic planning and a fixed source-reference support benchmark. The original completion criteria are retained. Reference judgments were defined before implementation and are independently inspectable against pinned source/model facts; they are agent-authored, not independent human expert ratings. M5 completion does not establish empirical intervention superiority, general biological reasoning accuracy or close M3/M6 validation gaps. The earlier [supported-work report](eligible_completion.md) preserves the preceding partial stage.

### M6. Test iterative research and the original disagreement hypothesis

Depends on a compatible measured candidate pool, mathematical predictions and independently assessable pathway evidence for the same task. A partial reporter or simulator-only replay can support method development while evidence is collected for the main study.

| Task | Work and deliverable |
|---|---|
| M6.1 | Specify the acquisition setting, candidate universe, objective and cost or matched query budget. Define how the three evidence sources align and how disagreement is measured, including uncertainty and feasibility. Freeze the evaluation protocol. |
| M6.2 | Implement comparable random, highest predicted outcome, uncertainty-guided and disagreement-guided policies. Control hidden outcome access, duplicate queries and refitting boundaries. |
| M6.3 | Execute repeated retrospective replay on measured candidate pools with identical initial observations and equal budgets. Evaluate best observed outcome, regret, budget to target, failure cases and variability. Compare to each appropriate baseline. |
| M6.4 | Document the hypothesis result, including negative findings and uncertainty, and support ingesting subsequently supplied experimental outcomes with provenance. |

Completion evidence is a preregistered, executed comparison with traceable acquisition history, compatible evidence and honest conclusions. Where the three-source evidence is unavailable, retain the main hypothesis as blocked and label any partial replay by its actual task.

### M7. Expand across organisms and integrate the research workbench

Depends on a reusable and evaluated first workflow. Work on further hosts should target compatible data and scientific gaps identified during the benchmark.

| Task | Work and deliverable |
|---|---|
| M7.1 | Choose the next industrial microorganism using matched metabolic models and independent measured outcomes. Repeat the relevant data, simulation and prediction validation stages for that host. A host with registry entries alone remains a model-supported scenario. |
| M7.2 | Compare multiple hosts for a common product under adequately matched conditions, using output units and uncertainty appropriate to each host. Evaluate host-specific models and any cross-host method on the supported generalization population. |
| M7.3 | Integrate the established scientific tools into the existing local workbench. Support target and organism selection, run exploration, pathway inspection, measured prediction, uncertainty, candidate selection, evidence and notebook export. |
| M7.4 | Test full application workflows, input/error handling, exported artifacts, accessibility and provenance on the supported tools. Record compute and response times. |

The supported E. coli integration now provides source-assay predictions, conditional fluxes, pathway sources and notebook export/history alongside yeast. Checks pass for these tools. Broader candidate selection, additional-host production and independent researcher usability remain incomplete.

The user requested early usability work on the existing yeast workbench after M2. Its interface follows an experiment-to-results workflow with example configurations, scientific detail available on demand, clearer visualizations and accessible controls. This foundation supports M7.3–M7.4 as the newly evaluated production workflow is integrated.

Completion evidence is a tested end-to-end workbench for the supported biological tasks, plus independently evaluated capability for additional organisms where the data permit. Broad claims about arbitrary organisms require corresponding evidence.

### M8. Independent validation, reproducibility and research release

Depends on the evaluated scientific capabilities being included in the release. Independent evaluation begins in earlier phases to avoid test access influencing development.

| Task | Work and deliverable |
|---|---|
| M8.1 | Review all benchmark protocols, dataset provenance, source licenses, claims, model cards, ablations, confidence intervals, independent evaluation, failure analyses and artifact hashes. Record coverage of each end-state capability. |
| M8.2 | Reproduce the release from documented commands in a compatible environment, including data acquisition or verified source availability, software tests, results, figures and the user workflow. |
| M8.3 | Design a prospective validation protocol and, if actual independent laboratory outcomes become available, score preregistered predictions with an unchanged evaluation procedure. Report physical findings and any unresolved gaps. |
| M8.4 | Publish a research report summarizing implementations, observed results, limitations, applicable organisms/products, and evidence for or against the central hypothesis. Update the user-facing documentation and roadmap. |

Completion evidence is a versioned and reproducible release with capability-by-capability status and scoped validation. Prospective biological validity depends on real experiments and may remain outstanding in a computational release.

## 5. Sequencing and scope control

| Release target | Definition | Milestones |
|---|---|---|
| Existing research prototype | Reproduce the archived reporter benchmark and local workbench | M0, scoped existing results |
| First measured-production modelling benchmark | Audited data and compatible mechanistic, ML and hybrid comparison | M1–M4 |
| Integrated research workflow | Pathway evidence, verified reasoning and experiment selection comparison | M5–M6 |
| Multi-organism research workbench | Evaluated additional host(s), integrated workflow and relevant independent validation | M7–M8 |

M0–M2 are complete. M3's earlier computational closure is preserved, while its expanded experimental-evidence closure is partial and blocked on compatible records. The user now prioritizes supported computational work with evidence blockers explicitly retained. [Data requests](m3_data_requests.md) remain prepared without external messages. The data-only production portion of M4 is evaluated, while hybrid M4.2 requires activity/measurement calibration and an evaluation plan accounting for prior final access. M5 pathway/evidence work and M7 integration of the evaluated predictor are independently available but do not replace this M3 requirement. The concrete next steps and dependencies are listed in the [tracker](progress.md). Defer optional enhancements until they solve a demonstrated need. Examples include genome-scale neural feature encoders, large-scale genome acquisition, dynamic models, a remote hosted app, autonomous planning at scale and new elaborate visualizations.

If new evidence suggests changing a benchmark or direction, record the reason, the affected tasks, the impact on the research question and the expected result before treating the change as the current plan. Use a new benchmark/version for outcome-informed changes to an assessed task. Routine corrective steps can proceed within the milestone, and independent work may continue when another task is blocked. The user controls significant changes to the overall project direction.

## 6. Ongoing maintenance

Before beginning further research or implementation, read the roadmap and tracker and identify the relevant task IDs. At each meaningful execution milestone and before completing a development session, update the tracker with actual status, evidence paths, results, blockers and the next action. Keep previous findings and the decision history available. Revise this roadmap when scope, dependencies, acceptance criteria or direction change, recording the change in the tracker. The README and existing scientific reports remain complementary sources for setup and detailed methods.
