# M3 assessment and first measured-production benchmark

December 30, 2026. E. coli marionette limonene v1. Roadmap 1.5.

The later [condition audit](m3_condition_audit.md) closes M3 as a scoped computational baseline with an explicit measured-validation gap under roadmap 1.7. The historical execution and M4 scoring described here retain their original scope and access record.

The subsequent [M3.1 route execution](limonene_route.md) adds a conditional limonene pathway model and supersedes this report's earlier implementation gap. This report retains the parent-only assessment and first M4 scoring as executed. Experimental medium/activity and assay mappings remain unresolved.

## Scope and status

The release now prioritizes the measured E. coli limonene task. Yeast retains its existing simulation and fluorescence workflow, and P. putida retains its simulation reference. A second evaluated production organism depends on suitable measurements.

M3 has a reproducible parent-reference baseline and an explicit compatibility assessment. The engineered study model remains incomplete. M4.1, M4.3 and M4.4 are complete for the three data-only models. M4.2 is ineligible with current mechanistic evidence. The central disagreement hypothesis remains open.

## M3 scientific compatibility

The study associates Ara with AtoB, Cho with HMGS, Cuma with HMGR and IPTG with the downstream module. These associations identify transcriptional targets. Quantitative enzyme capacities remain unresolved. The assay samples an organic extraction phase, which requires an explicit measurement bridge before comparing concentrations with flux. [Primary paper](https://pubs.acs.org/doi/10.1021/acsomega.2c00483)

The existing [study context](../data/foundation_v1/study_context.json) records supplemented M9, glucose and casamino acids, 48 hours after induction, 30 degrees C, 250 rpm and dodecane overlay. These conditions were retained as documentary evidence. Uptake limits in mmol/gDW/h cannot be inferred from medium composition or agitation alone.

The [compatibility assessment](../data/mechanistic_v1/compatibility.json) identifies five outstanding mappings involving strain, pathway, medium, induction and measurement. ACACT1r, IPDDI and DMATT are native reference reactions. Their equations, GPRs and annotations were exported. A complete engineered mevalonate route and registered limonene objective remain absent.

Local full-text acquisition failed with Europe PMC HTTP 500 and publisher HTTP 403. Indexed primary-paper text was inspected online. URLs, sections and access failures are recorded in the assessment. No local full-text snapshot was acquired.

## M3 numerical findings

The [executed assessment](../results/m3_v1/parent_reference/assessment.json) uses the checksum-verified iML1515 model and its published default medium with GLPK. All reported optimal growth scenarios passed the existing 1e-7 mass-balance and bounds tolerance.

| Calculation | Observed result |
|---|---|
| Default FBA maximum growth | 0.8769972144 per hour |
| Default pFBA biomass flux | 0.8769972144 per hour |
| Default-medium blocked reactions | 968 |
| Chemistry discrepancies, including boundaries and biomass | 340 |
| Missing formula/charge or unassessable chemistry | 0 |
| Uptake sensitivity | 16 scenarios, 11 optimal and 5 infeasible |
| Native reaction knockout scenarios | ACACT1r, IPDDI and DMATT |
| Closed-boundary growth with maintenance relaxed | Approximately zero within numerical tolerance |
| Closed-boundary ATP maintenance maximum | Approximately zero within numerical tolerance |
| Archived evidence checks | All 18 preserved hashes matched |

Five infeasible sensitivity scenarios comprise all four zero-glucose cases and the glucose-cap 1, oxygen-cap 0 case. The default ATP maintenance requirement was retained in the sensitivity grid. It was relaxed to zero only for the closed-boundary growth and ATP screens. Tiny positive or negative solver residuals are retained in the JSON. The ATP screen covers one compartment and cofactor.

The chemistry report includes artificial reactions and documents every discrepancy. Of the 340 discrepancies, 337 are boundary reactions. The remaining entries are PUACGAMS and two biomass reactions. These counts do not establish biological accuracy. Selected FVA ranges use 90% of maximal growth. A limonene production envelope remains ineligible. Model isolation and repeated baseline optimization were checked. The [sensitivity figure](../results/m3_v1/parent_reference/sensitivity.png) shows hypothetical nutrient restrictions. The output manifest checksums the report, flux table, FVA table, chemistry details and figure.

An initial implementation checked the original broad artifact manifest and stopped on four previously changed code/document/runtime files. The run was corrected to use the established M0 preservation record of 18 scientific artifacts. Historical manifests were retained.

## M4 training and evaluation

The [training plan](../data/production_models_v1/plan.json) was recorded before model training. The [scoring plan](../data/production_models_v1/scoring_plan.json) was recorded before final label access. Both preserve the M1 protocol, target definition and 57/12/12 group split.

Each input profile contributes one mean measured concentration and receives equal weight. Models use only the four planned numeric inducer concentrations. Mean regression provides the trivial baseline. Ridge uses fold-fitted standardization and five candidate regularization strengths. Extra Trees uses 128 trees, three candidate leaf sizes, one worker and seed 1729.

Five outer GroupKFold splits generated nested development predictions. Hyperparameter selection used three inner group folds. All preprocessing was fitted inside its training fold. Pooled development MAE selected Extra Trees before calibration and final scoring. Development MAEs were 14.4184 mg/L for mean, 10.5960 for ridge and 2.2634 for Extra Trees.

Models were fitted on the 57 development groups. The separate 12 calibration groups supplied absolute residuals. At nominal 80% coverage, the finite-sample conformal radius uses the 11th ordered residual. Calibration outcomes influenced interval radii only. Point predictions and intervals were retained without clipping.

Checkpoints, calibration, development predictions and final feature-only predictions were published together with hashes. Checkpoint inference reproduced every final prediction and interval before label access. The [access ledger](../results/production_v1/final_access.json) records the freeze, scoring code and scoring plan before final outcomes were read. Public outcomes had previously been inspected for eligibility during M1–M2. This is a retrospective public-data evaluation.

| Model | Final MAE mg/L | RMSE mg/L | R-squared | Nominal 80% coverage | Mean interval width mg/L |
|---|---|---|---|---|---|
| Mean | 16.8305 | 18.7459 | -0.0008 | 11/12 | 52.6081 |
| Ridge | 8.2253 | 10.6597 | 0.6764 | 12/12 | 47.2187 |
| Extra Trees, development-selected | 2.3103 | 3.1124 | 0.9724 | 12/12 | 13.6587 |

The Extra Trees MAE profile-bootstrap 95% interval is 1.1820–3.5326 mg/L. The paired trees-minus-ridge MAE interval is -9.8575 to -2.1007 mg/L. These calculations use 5,000 paired profile resamples with seed 1729. Only 12 final profiles contribute. Shared experimental days may invalidate independent-profile resampling and exchangeability assumptions. Observed 12/12 interval coverage has substantial sampling uncertainty.

The claim is confined to unseen combinations of the studied induction levels in this one engineered system and experimental protocol. It estimates the source assay's profile mean in mg/L. Individual-replicate uncertainty, broth titer, production flux, yield, new-study performance, other strains and cross-host rankings remain unevaluated. Final outcomes have now been accessed. Further outcome-informed changes require a new benchmark/version and honest accounting of this access.

## Reproduction and verification

Use a new destination for each execution. Existing scientific output directories are protected against overwrite.

```powershell
uv sync --locked --all-groups
uv run --locked python -m bioforge.mechanistic --output results/m3_v1/reproduction_002
uv run --locked python -m bioforge.production --output results/production_v1/reproduction_002
uv run --locked python -m bioforge.production_score --run results/production_v1/run_001 --output results/production_v1/scoring_001
uv run --locked python -m pytest -q
```

The scoring command verifies the original evaluated freeze and returns existing scores on repeat execution. Its ledger prevents switching to a different freeze for this benchmark. Reproduction training can verify computational consistency against the saved models without interpreting the previously accessed final cohort as fresh evaluation.

The initial 52 existing tests passed. Three new regression checks exercise the finite-sample conformal statistic, training partition access and group isolation, checkpoint prediction reproduction, tamper detection, overwrite protection and incomplete chemistry handling. The first combined suite returned 54 passed and one failure because the archived yeast fingerprint includes every top-level module, including the three new independent modules. Excluding those additions reproduced the previous runtime hash exactly. The prior compatibility record was preserved under [m3_v1](../results/m3_v1/prior_runtime_compatibility.json), the runtime registration was updated and archived inference was reproduced. The session's final verification record is [verification.json](../results/m3_v1/verification.json). Existing SWIG deprecation warnings remain visible. Dependencies and uv.lock were retained.

## Remaining work

M3.1 needs a reaction-by-reaction engineered-route specification with enzyme/cofactor and stereochemical evidence. M3.2–M3.4 then need a justified medium and induction assumption analysis, engineered-model production feasibility and a compatible measured-accuracy assessment. M4.2 depends on those findings. The three data-only baselines and frozen scoring provide the reference for future comparisons.

M5 pathway validation and independently evaluated reasoning, M6 disagreement-guided selection, M7 production integration and a second evaluated organism, and M8 independent/prospective validation remain open. The next concrete task is the engineered-route specification and its source audit. Independent-study production evidence can be investigated alongside it.
