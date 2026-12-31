# M5 pathway analysis and evidence-grounded tools

December 31, 2026. Roadmap 2.1. This completes the supported computational deliverables of M5.1–M5.4: structured pathway evidence, route/intervention analysis, typed execution, evidence retrieval, deterministic planning and bounded claim-support evaluation. The existing milestone acceptance criterion is retained. Independent human expert ratings, general biological reasoning accuracy and experimental intervention superiority are not established by this work.

The organism/product remains E. coli limonene. The yeast–ethanol source screen is a candidate for later work, not a replacement benchmark. Expanded M3 experimental calibration, M4.2 hybrid eligibility and M6's central hypothesis remain open.

## Deliverables

| Task | Executed deliverable | Limit |
|---|---|---|
| M5.1 | Nine source-linked function records with GPRs, compartments, coefficients, cofactors, directions, bounds and representative fluxes | Model functional labels and assumptions retain their scope; actual activity/thermodynamics are not inferred |
| M5.2 | Five precursor/control conditions at one absolute growth requirement, selected pFBA/FVA, host attachment/chemistry checks and a GPR intervention | No condition-matched independent genetic-intervention labels exist for an empirical design-method comparison |
| M5.3 | Six allowlisted scientific tools, numeric field/unit verification, typed validation, provenance and explicit errors | Deterministic software verification does not establish biological accuracy |
| M5.4 | Eighteen-card approved corpus, BM25/overlap retrieval comparison, cited structured support checker and deterministic task planner | Reference judgments are source/model-derived and agent-authored, not independent human ratings or unrestricted prose entailment |

## Source integrity and judgment protocol

The [protocol](../data/m5_completion_v1/protocol.json), [reference judgments](../data/m5_completion_v1/reference_judgments.json), [reference freeze](../data/m5_completion_v1/reference_freeze.json) and [source freeze](../data/m5_completion_v1/source_freeze.json) were written before retrieval/support implementation and first benchmark execution. Reference labels are not parsed to construct the index or decide claims. The evaluation harness loads them only for scoring. Their hashes are checked on execution. No tuning, query rewriting or reference-label changes followed the first evaluation.

The corpus contains nine chemistry/construct cards, export/gene/thermodynamic cards and six condition/assay cards. Primary snapshots are pinned, and every card includes locators, source hashes and semantic scope. Model-cofactor statements are explicitly about the recorded representation, rather than measured catalytic selectivity. Missing activity and reporting inputs do not become numeric facts. Neither held-out concentration labels nor arbitrary filesystem paths are permitted as retrieval sources. Raw third-party snapshots remain excluded from Git; the corpus retains curated summaries, reaction facts and attribution.

The support checker accepts an explicit subject, predicate, typed value and approved citation IDs. It returns `supported`, `contradicted` or `insufficient_evidence`. A true model statement with irrelevant citations remains insufficiently supported. Missing calibration, quantitative activity, unknown assay basis and out-of-domain subjects abstain. Unknown citation IDs and invalid requests are validation errors. This deliberately bounded task avoids claiming a general scientific text-entailment capability.

## Retrieval and claim results

The reference set has twenty answerable retrieval queries and four out-of-corpus queries. Both standard lexical methods and all per-query results are reported.

| Method | Hit at 1 | Recall at 3 | MRR at 3 | nDCG at 3 | Empty results on four out-of-corpus queries |
|---|---|---|---|---|---|
| Token overlap | 0.90 | 1.00 | 0.95 | 0.963093 | 4/4 |
| BM25, fixed k1=1.2/b=0.75 | 0.95 | 1.00 | 0.966667 | 0.975 | 4/4 |

BM25's one top-rank miss is r04, “HMG synthase Cho input module.” It ranks LS and GPPS before HMGS, although HMGS is in the first three. The query/reference and unsuccessful top rank are retained. No correction was made to make the benchmark appear perfect. Similarity scores are not probabilities of truth, and these twenty-four queries do not establish broad retrieval generalization.

All eighteen bounded claim cases match the source-reference judgments: seven supported, five contradicted and six insufficient-evidence cases. Unsupported-claim false support is zero on this set. A conditional HMGR model-cofactor statement can be supported; a measured enzyme capacity is not established merely by citing an induction-context card. The full confusion matrix and cited evidence are retained. These results are not an independent expert biological-accuracy score.

The planner records provider/model `none`, fixed typed task-to-tool mapping, arguments, citations/results and zero external inference cost. No remote LLM was necessary for this small bounded task. Open-ended LLM planning and an independently annotated biological reasoning benchmark remain future extensions, rather than hidden implemented capabilities.

## Route and intervention results

Every comparison uses the same absolute growth floor, half the unperturbed extension's maximum. This avoids giving a more damaged scenario an easier growth-retention requirement. Model defaults remain glucose cap 10 and oxygen cap 1000 mmol/gDW/h; they are not study-specific measured uptake bounds.

| Condition | Result at the common growth floor |
|---|---|
| Both precursor routes | Optimal export about 1.964709 mmol/gDW/h |
| MVA-only, DXPRIi blocked | Optimal export about 1.961032 mmol/gDW/h |
| Native MEP-only, added HMGS blocked | Optimal export about 1.895426 mmol/gDW/h |
| Both precursor entries blocked | Infeasible at the growth floor; no invented zero-production measurement |
| LS blocked | Feasible growth with zero limonene export |

Each feasible optimum has passing residual/bound and pFBA checks. FVA retains 90% of each condition's optimal export at the common growth floor; ranges are not statistical confidence intervals. The tnaA/b3708 GPR case disables TRPAS2 while shared functions retain other isozymes. glvC/b3683 is explicitly unassessable in the model's GPR coverage. No reaction is invented for it. New-route balance and native attachment are recorded, together with inherited parent-quality limitations. Native-overlap and duplicate-function fluxes remain non-identifiable. Neither maximal export nor a zero-copy flux proves a measured genetic benefit or enzyme dispensability.

## Artifacts and checks

Canonical results are [run_005](../results/m5_completion_v1/run_005/assessment.json), repeated in run_006. They include corpus, full query rankings, reference claim judgments, planner executions, route/control results, source/code/lock hashes and manifests. Earlier successful runs retain their history. A Windows directory-lock failure stopped an attempted run_004 before publication. Bounded retries were added to atomic directory publication, with a test proving that an existing output is never overwritten.

The final suite passes 103 tests with two existing SWIG warnings. The [browser report](../results/m5_completion_v1/browser_003/browser_validation.json) executes evidence search, empty retrieval, all three support states, route comparison and saved-run detail/download. Desktop/mobile scoped accessibility checks pass with zero violations, no horizontal overflow and no page errors. This does not establish independent researcher usability. The original yeast tools and evaluated production inference retain their regression checks.

[Final verification](../results/m5_completion_v1/verification.json) checks repeated scientific results, frozen inputs, prior scientific artifacts, unchanged M4 predictions and the single original final-access attempt. No dependencies, training, final scoring, author messages or public deployment were added. The user authorized committing and pushing the reviewed project changes to the existing Git remote. Raw source files, local environments and private run notebooks remain ignored.

```powershell
uv sync --locked --all-groups
# Recover original data/model snapshots if absent, using docs/reproducibility.md.
uv run --locked python -m bioforge.limonene restore-sources
uv run --locked python -m bioforge.condition_audit --restore-sources
uv run --locked python -m bioforge.m5 --output results/m5_completion_v1/reproduction_007
uv run --locked python -m pytest -q
uv run --locked python -m bioforge_ui --port 8881
# In a second terminal:
uv run --locked python -m scripts.validate_m5_ui --base http://127.0.0.1:8881 --output results/m5_completion_v1/browser_reproduction_004
```

M5's completed computational stage does not close the unresolved M3 measurement bridge, justify hybrid calibration or test the three-source disagreement hypothesis. Independent expert review, compatible intervention measurements, additional-host validation and prospective biological outcomes remain explicitly separate validation requirements.
