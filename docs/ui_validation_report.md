# UI implementation and validation

The local Bioforge interface is implemented and exercised against the real saved metabolic model and frozen reporter checkpoints. It runs on loopback using Python's standard HTTP server; it requires the existing scientific environment, not a paid API or a frontend build service.

## Executed checks

- **44 pytest checks passed** across the existing scientific suite and 18 new interface/API tests. The complete report is results/ui/all_tests.xml. Existing scientific checks are preserved rather than replaced by UI smoke tests.
- **Browser integration passed** in installed Chrome with headless software WebGL: actual glucose changes, solver output, optional FVA ranges, 3,493-row flux CSV export, predictor output, checkpoint-download hash, dataset expansion, saved-run restore without execution, WebGL loss/recovery, all mobile pages, and no uncaught page errors. Machine-readable results: results/ui/browser_validation.json.
- **Keyboard/help checks passed:** modal focus stays inside the overlay, Escape closes it and restores focus, units and map explanations open, both credited image files load, mobile overlays fit, and reactions can be inspected without canvas pointing. Report: results/ui/accessibility_validation.json.
- The final automated WCAG-tagged axe checks reported zero violations on the four main pages and quick-start overlay. Incomplete findings and limited automation scope are retained in the report. This is not complete accessibility certification.

Initial verification exposed and corrected a NumPy Boolean JSON-serialization issue, sandbox loopback isolation, a browser-test CSP-evaluation issue, insufficient text contrast and a modal Tab-cycle gap. No unsuccessful initial check is represented as having passed. The final results supersede those development failures.

## Scientific integration

The metabolic controls set bounded glucose/oxygen uptake and selected knockout genes. Each scenario independently calculates maximum growth, applies the selected objective and growth requirement, obtains a parsimonious flux solution, checks numerical residuals/bounds, and computes nine envelope points. Infeasible or nonoptimal points retain their status and are omitted from the plot. The FVA table retains signed exchange rates and clearly states that feasible ranges are not statistical intervals.

The reporter tools load the original serialized pipelines, verify checkpoint/calibration hashes and use promoter categories from their fitted training encoders. They do not refit, tune, read final-test labels or update calibration. The original development-selected tree estimator remains selected despite the documented final-cohort reversal. Predictor downloads match the stored checkpoint hashes.

The API validates strict typed arguments, finite bounds, gene/category allowlists, host and origin, request size and document paths. It accepts no arbitrary code, shell commands, file uploads or unrestricted retrieval. Invalid inputs and failed tool executions are distinct from negative biological labels. Each executed run is saved to a new exclusive UUID file with inputs, outputs, status, software/source hashes and evidence category. Personal run files are excluded from Git.

## Boundaries

The implemented UI does not complete the independent scientific objectives that were previously blocked. The three-source disagreement hypothesis still lacks aligned independent production/flux/pathway labels. Six selected measured product designs do not justify titer training. Condition-matched enzyme/thermodynamic constraints, complete model curation, new-study validation, independently rated reasoning/pathway benchmarks and prospective physical experiments remain incomplete.

The 3D mapping is a selected schematic network, not a physical whole-cell simulation. Images are licensed reference microscopy, not the exact experimental clones or new evidence. The service is intended for a trusted local machine; it is not a hardened multiuser internet deployment. Browser checks used software rendering and do not establish performance on all graphics hardware. Human assistive-technology and usability review remain useful next checks.

Launch and reproduction commands are in docs/ui_guide.md. Image sources and applied design guidance are in docs/ui_design.md.

The retained validation artifacts are the combined Python test report, browser integration report, accessibility report, and README preview. Redundant intermediate reports, inspection screenshots and copied download fixtures have been removed. Browser checks now clean temporary downloads and screenshots automatically; additional screenshots can be requested with `--diagnostics`.
