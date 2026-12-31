# M3 evidence-resolution assessment

December 31, 2026. M3.1, M3.3 and M3.4. Roadmap 1.8.

The user requested full M3 completion without the previously accepted measured-validation gap. That expands the active completion target. The earlier scoped computational milestone remains a historical result. Full completion for the selected Marionette limonene task remains blocked by unavailable compatible measurements. This session implements the measurement calculation, curates a source-supported strain derivative and executes a quantitative external growth comparison. It also records negative results and targeted data requests.

The [requirement register](../data/m3_resolution_v1/gaps.json) identifies four remaining evidence requirements. Software checks and external references do not satisfy those requirements automatically. The [execution plan](../data/m3_resolution_v1/plan.json) records the comparison, source inputs, scenario selection, units and interpretation. No production labels were fitted, rescaled or rescored.

## Strain curation

The original sensor supplement's Table 8, printed page 12/PDF page 13, documents Marionette-Wild sequence differences. Figure 9 documents integration into glvC. The table was rendered and visually checked. The existing frozen reference assembly maps glvC to b3683 and tnaA to b3708. Coordinate values from the older reference were not transferred to the newer assembly. [Primary sensor study](https://doi.org/10.1038/s41589-018-0168-3)

The new derivative `iML1515_limonene_marionette_evidence_v2` retains the existing limonene stoichiometry. It represents the reported tnaA IS5A disruption as loss of gene function, with that functional assumption explicitly recorded. Native GPR logic disables TRPAS2. CYSDS and SERD_L retain other isozymes and remain available. The source also documents glvC replacement, but this gene is absent from iML1515 GPR coverage. No reaction was invented for it. The source's ylbE reference-frame correction and fliK missense change were recorded without assigning unsupported metabolic consequences.

The v1 model and earlier runs remain unchanged. The new derivative passes reference, MVA-only and LS-off checks, as well as JSON/SBML round trips. It represents the published reference strain with explicit model coverage limits. It does not establish the actual production isolate's complete sequence, regulatory burden, enzyme abundance or activity.

## Explicit flux-to-assay calculation

`bioforge.m3_validation.integrate_product_mass` integrates molecular weight times q(t) times X(t) times V(t), with units mg/mmol, mmol/gDW/h, gDW/L, L and hours. All trajectories and the molecular weight are supplied explicitly. The calculation uses separately piecewise-linear inputs and exactly integrates their cubic product on each interval. Nonnegative Bernstein-basis terms avoid polynomial cancellation. It performs no extrapolation or biomass inference.

`assay_concentrations` requires formation mass, new-product recovery, initial product mass, initial-mass retention, overlay volume, dilution, culture reference volume and an identified reporting basis. It reports conditional overlay, vial and recovered-culture-equivalent concentrations separately. The recovered-culture-equivalent value is not automatically total biological production. Recovery and retention must account for applicable losses before vial dilution. Unknown bases and invalid physical inputs are rejected; zero initial product inventory is not assumed.

Analytical integrals, independent adaptive quadrature, interval subdivision, initial inventory, dilution and non-identifiability checks verify the arithmetic. The saved worked example is synthetic and labelled accordingly. Matched biomass and assay inputs for the actual production cultures remain missing, so this implementation has not produced a validated mechanistic mg/L predictor.

## External measured growth comparison

Both wild-type MG1655 rows from Table 3 of Harder et al. were included. Their published glucose uptake means were fixed as model inputs. The parent iML1515 model was not fitted. Two specified variants retain unconstrained acetate secretion or fix acetate secretion to the product of the reported mean acetate yield and mean glucose uptake. The latter is an explicit approximation; raw replicate covariance is unavailable. Registered inorganic-medium defaults remain conditional inputs. A complete experimental medium-rate reconstruction was not established. [Primary uptake paper](https://doi.org/10.1002/bit.26446)

| Temperature | Reported growth, 1/h | Model maximum with glucose input, 1/h | Model maximum with glucose and acetate inputs, 1/h |
|---|---|---|---|
| 30 degrees C | 0.36 | 0.367817 | 0.331571 |
| 37 degrees C | 0.71 | 0.662130 | 0.598783 |

Descriptive mean absolute deviations across the two condition means are 0.027843 and 0.069823 per hour respectively. The maximum-growth assumption does not by itself establish actual growth prediction. The comparison was exploratory, its observations were previously seen, and overlap with model construction/curation was not excluded. It is neither blinded validation nor evidence of mechanistic limonene concentration accuracy. No temperature correction or maintenance fitting was applied.

Sixty predefined uptake/oxygen/acetate sensitivity scenarios solved optimally and passed independent numerical checks. The reported plus/minus uptake values were used as sensitivity offsets, without assigning confidence-interval meaning. Oxygen caps are hypothetical scenarios, not measured bounds or a calibrated uncertainty distribution. A separate diagnostic fixed reported glucose, acetate and growth simultaneously. Both mean-condition combinations were infeasible under these model assumptions. These negative results remain visible; growth was not used to tune any prediction scenario. The infeasibility is conditional on the chosen model and inputs and does not establish an inconsistency in the experimental study.

An initial low-oxygen solve had maximum mass-balance residual 2.150867e-7, exceeding the existing 1e-7 acceptance threshold. That attempt stopped before publishing a result directory. Tightening GLPK feasibility tolerance to 1e-9 resolved this numerical issue. Acceptance remained 1e-7. Solver settings and model bounds are restored even when a solve raises an exception. A separate initial curation test incorrectly compared printed reaction arrows, which change when bounds are disabled; the guard was corrected to compare stoichiometric coefficients and GPRs directly. These were implementation diagnostics, not biological evidence.

## Additional acquisition

The related model's public repository has one returned branch, no forks and no releases at inspection. Its author catalog returned three public repositories, with no additional fitting-data repository identified by names/descriptions. The 2024 preprint supplement contains rate laws and isotope conversion tables with plotted figures. The 2025 follow-up supplement contains three figures, including dry biomass, but no embedded workbook, chart-data part or numerical table. The specific fitting file remains unlocated in these checked sources. Figure digitisation was not performed or passed off as raw data. [Pinned repository](https://github.com/heeyanting93/CBioOmics_COPASI/tree/5c2d78c73c6821859e33264bc48e76fdf0420f7d), [preprint](https://doi.org/10.21203/rs.3.rs-4280267/v1), [2025 follow-up](https://doi.org/10.1007/s11306-025-02254-y)

The attempted NCBI retrieval of the background medium citation returned HTTP 200 with an error body, not XML evidence. The browser source returned a browser-check page. Both failures are recorded. Nine additional public snapshots have [byte counts and hashes](../data/m3_resolution_v1/source_manifest.json), with findings in the [acquisition log](../data/m3_resolution_v1/acquisition_log.json). Raw snapshots remain local under ignored data/raw paths and retain source-specific terms.

## Evidence and remaining work

Current [run_003](../results/m3_resolution_v1/run_003/assessment.json) includes the plan snapshot, source/code hashes, all growth comparisons and sensitivities, joint-feasibility diagnostics, strain provenance, exported JSON/SBML models, a comparison plot and the synthetic measurement example. `run_004` is the repeat. Earlier runs remain diagnostic/history artifacts. Final checks and regression evidence are under [verification.json](../results/m3_resolution_v1/verification.json).

The full regression suite passed 76 tests with two existing SWIG deprecation warnings. These tests establish software behaviour and arithmetic checks; they do not supply missing experimental validation.

Full selected-task completion requires condition-aligned resource/strain constraints, a justified design-specific activity mapping, identified biomass/assay inputs, and measured mechanistic evaluation with an eligible access history. The related model's fitting records could support a separately audited study if units and overlap are resolved. They would not automatically calibrate the original Marionette cohort. If required quantities were never measured, compatible new laboratory observations are necessary.

Two concrete [data-request drafts](m3_data_requests.md) specify the original-study records and the related model's exact missing file, normalisation, biomass and overlap questions. No messages were sent and no sender identity was invented. A future hybrid comparison also requires a new evaluation plan acknowledging the original final cohort's prior access.

```powershell
uv sync --locked --all-groups
uv run --locked python -m bioforge.m3_validation --output results/m3_resolution_v1/reproduction_005
uv run --locked python -m pytest -q
```

The assessment requires the existing pinned model/pathway/condition sources and the uptake PDF from the prior evidence search. Existing restoration commands are in the earlier reports, and the PDF's URL, size and hash are in the search source manifest. This session changed no dependencies. Reproduction must use a new output directory and preserve earlier scoring history.
