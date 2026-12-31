# Completion of supported computational work

December 31, 2026. Roadmap 2.0. User direction: finish work supported by current evidence and explicitly mark unfinished requirements. This report covers M4 review, M5.1–M5.3, the supported M7.3–M7.4 integration, and the current-release M8 evidence review/reproduction. It does not close the expanded M3 validation target or the central research hypothesis.

## Completed work

The evaluated mean, Ridge and Extra Trees models now have a reusable typed inference entry point. It verifies the evaluated checkpoint manifest, selected checkpoint and training provenance before prediction. Only the three studied levels of each inducer are accepted. It returns source-assay mg/L at 48 hours, the frozen profile-mean uncertainty interval, hashes and applicability limits. It reads no new final outcomes, performs no training and does not convert the source measurement to broth titer. The existing M4 training/scoring results remain unchanged.

M5.1 provides nine structured pathway-function records with enzymes, model GPRs, compartments, coefficients, cofactors, directions, bounds, representative executed fluxes and primary-source links. Chemistry checks and source hashes come from the versioned limonene extension. Plasmid GPR labels remain functional labels rather than asserted genomic loci. Thermodynamics and enzyme capacity are explicitly uncalibrated.

The conditional part of M5.2 evaluates eighteen scenarios: HMGS, HMGR and LS flux caps at 0, 0.1 and 1 mmol/gDW/h, with native MEP retained or blocked at DXPRIi. These compare restrictions under the existing model assumptions. They are not optimized genetic designs or experimentally supported intervention recommendations. With native MEP retained, blocking added HMGS/HMGR still allows about 1.895447 mmol/gDW/h export. Blocking either under MVA-only conditions stops export within numerical tolerance; LS restriction to zero stops both. This documents bypass/connectivity and does not establish that a biological enzyme is dispensable. Independent pathway/design-method comparisons remain unavailable.

M5.3 adds allowlisted typed execution for production prediction, conditional limonene simulation and source-backed pathway inspection. Numerical claims point to executed result fields and retain their units. Tests reject altered values, wrong units, unsupported tools, invalid doses and extra arguments. These are deterministic execution and verification tools. Independent biological claim rating and LLM planning have not been evaluated.

The Lab now includes a separate E. coli limonene panel alongside the archived yeast workflow. Prediction and simulation have separate controls, outputs and units. Users can inspect pathway equations/sources, download each executed run and locate it in notebook history. The server retains loopback/same-origin/JSON boundaries and the existing report allowlist. Historical UI metadata/evidence wording was corrected so it no longer says every production predictor is unavailable. P. putida remains a registry/CLI simulation reference; no additional host production accuracy is claimed.

## Verification

Current M5 evidence is [run_002](../results/m5_v1/run_002/assessment.json), repeated in run_003. Run_001 preserves implementation history. Results include [pathway records](../results/m5_v1/run_002/pathway.json), [all intervention scenarios](../results/m5_v1/run_002/interventions.json), code/lock hashes and typed execution examples. Only expected timestamp fields are ignored when checking repeated execution.

The full Python suite passed 92 tests with two existing SWIG deprecation warnings. Tests reproduce all three model outputs/intervals directly from evaluated checkpoints, reject unstudied or invalid inputs, check claim units, verify balanced/source-linked pathway records and exercise HTTP export/history for the new tools. New inference does not open the original concentration workbook or final outcomes.

The [browser verification](../results/eligible_completion_v1/browser_run_002/browser_validation.json) executes prediction, flux simulation and all nine pathway records, downloads a run and checks notebook presence. At 1440-pixel desktop and 390-pixel mobile widths, automated checks find zero accessibility violations in the new panel, no horizontal overflow and no page errors. The first browser attempt used a string predicate incompatible with the existing CSP; the validation script was corrected to use function predicates without weakening CSP. The first completed audit exposed caption contrast; CSS was corrected and its failed report retained in browser_run_001. These checks do not establish independent researcher usability or physical accuracy.

Source/scoring preservation and current artifacts are checked in [verification.json](../results/eligible_completion_v1/verification.json). The original scientific artifacts, M4 checkpoints/predictions and final-access history retain their prior evidence. No dependencies were changed. The [machine-readable task register](../data/workflow_v1/task_status.json) records completed, partial, blocked and deferred tasks without treating optional extensions as requirements.

## Unfinished work and dependencies

| Work | Actual status and requirement |
|---|---|
| M3.1/M3.3/M3.4 expanded validation | Partial/blocked on the four existing strain/constraint, activity, measurement-bridge and production-evaluation requirements. |
| M3.5 advanced mechanistic extensions | Deferred, optional; relevant calibration data and comparison question required. |
| M4.2 hybrid comparison | Blocked on compatible design-specific mechanistic features and a new eligible evaluation plan. |
| M4.5 advanced ML | Deferred, optional; no demonstrated need to add complexity to the small current cohort. |
| M5.2 biological route/design performance | Conditional computation complete; independent intervention labels and applicable thermodynamic/enzyme evidence remain missing. |
| M5.4 retrieval/planning evaluation | Source-backed pathway inspection available. Independently judged retrieval/claim-support evaluation and any justified LLM planning remain uncompleted. No AI-reasoning accuracy claim. |
| M6 central disagreement hypothesis | Blocked on aligned mechanistic, pathway and measured evidence for the same candidate pool. Historical reporter replay is a different scoped task. |
| M7.1/M7.2 additional-host production/comparison | Blocked on independent compatible outcomes and adequately matched cross-host conditions. Registry coverage alone does not satisfy this. |
| M7 broader workbench | Supported E. coli/yeast integration tested. Additional supported-host workflows, broader candidate selection and independent researcher usability remain partial. |
| M8 independent/prospective research validation | Not performed. Current supported-release claims/reproduction are audited, while new-study and laboratory outcomes remain unavailable. |
| M8.4 external research publication | Local report prepared. External publication and a final report on the blocked research hypothesis are not completed. |

The already-scored final cohort cannot become a fresh validation set for subsequent outcome-informed changes. Unknown measurements and unsuccessful public searches remain documented. No messages were sent to authors and no public deployment or publication was performed.

## Reproduction

```powershell
uv sync --locked --all-groups
uv run --locked python -m bioforge.workflow --output results/m5_v1/reproduction_004
uv run --locked python -m pytest -q
uv run --locked python -m bioforge_ui --port 8879
# In a second terminal:
uv run --locked python -m scripts.validate_eligible_ui --output results/eligible_completion_v1/browser_reproduction_003
```

This reproduction uses the current compatible Python 3.14 checkout and checksum-verified source/model files. It does not claim a separate-machine clean-install exercise. The browser command requires the optional locked UI development group and installed Chromium. Missing source snapshots must be recovered through the existing manifests/restoration commands, preserving their terms and exact hashes. Existing output directories are protected by the scientific build command; choose new locations for every scientific run.
