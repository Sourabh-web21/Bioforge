# Interactive Bioforge workbench

The local interface runs the saved yeast metabolic reconstruction and the three frozen reporter predictors. It includes real solver-backed controls, a rotatable 3D reaction network, a prediction panel, archived evidence, and an immutable run notebook. The network is a selected schematic reaction neighborhood; positions are not a physical cell structure and moving particles are visual indicators of flux, not molecular dynamics.

From PowerShell in the repository, with [UV installed](https://docs.astral.sh/uv/getting-started/installation/):

```powershell
uv sync --locked
uv run --locked python -m bioforge_ui
```

Open http://127.0.0.1:8765. Alternatively, run `./Start-Bioforge.ps1` to synchronize the locked environment, start a hidden local server and open your browser. If PowerShell script execution is restricted, use the UV command. To stop a foreground server, press Ctrl+C. The launcher records the server process ID in runs/ui/server.pid. Change ports with `uv run --locked python -m bioforge_ui --port 8766` or `./Start-Bioforge.ps1 -Port 8766`.

For a new checkout, `uv sync --locked` creates or synchronizes the local `.venv` for Python 3.14 using `uv.lock`. The UI uses the included results/yeast_model.xml and results/checkpoints. The existing scientific reproduction commands still require their acquisition steps. The browser modules are pinned to Three.js 0.187.0 and vendored with their MIT license and hashes. Reacquire browser dependencies only if needed using `uv run --locked python scripts/vendor_ui.py`.

## Metabolic workbench

The **Guided** view starts with three editable examples: optimize tryptophan export, increase glucose uptake, and maximize growth. Selecting an example loads its inputs. Press **Run experiment** to execute the solver. Read the result cards and the growth–product trade-off curve beside the experiment settings. Expand **Exact envelope values** for the numerical results and solver status of every point. If you edit inputs after a run, the result notice identifies that another calculation is needed. A completed run also displays its recorded settings and the change in growth and export from the previous different scenario.

Select **Detailed** in the header to expand the scientific controls, exact result tables and evidence throughout the workbench. Guided mode keeps these controls reachable in their sections; switching modes preserves the experiment settings and recorded results. The chosen view is remembered in the browser.

Glucose availability and oxygen availability are **uptake caps in mmol per gram dry biomass per hour**. They are rates, not glucose concentrations or oxygen percentages. All other exchange bounds retain the supplied model medium. Glucose is bounded to 0–20, oxygen to 0–1000. A value of zero prevents uptake of that resource. High oxygen means a loose model constraint, not a calibrated culture aeration setting.

Choose growth to maximize the original biomass objective. Choose product export to maximize tryptophan exchange while retaining the selected percentage of maximum feasible growth **under the same medium and knockouts**. Growth retention is ignored when the objective is growth. The backend computes maximum growth first, then applies a minimum-growth constraint for product optimization. Parsimonious FBA resolves the resulting optimum by minimizing overall flux. It does not turn the model into a kinetic cell simulation.

Optional gene knockouts use exact model GPR logic for five allowlisted source-study gene identifiers. A full knockout differs from promoter-driven knockdown and overexpression, so these changes are not automatically applied to the reporter predictor. Optional FVA shows feasible exchange ranges at 99% of the selected objective under its constraints; these are not statistical intervals. Open the run record for the FVA values.

The production envelope solves nine minimum-growth scenarios. A failed/infeasible/nonoptimal point is saved with its status and omitted from the curve; no successful point is invented. Very tight optimum constraints can reveal numerical solver sensitivity. Numerical mass-balance residuals and bound exceedances are checked at 1e-7; passing that tolerance is not chemical or experimental validation. Known model quality findings remain visible under Evidence & validation.

Drag the 3D view to orbit, scroll or use the zoom buttons to zoom, and click a node or use the reaction selector to inspect its equation, compartments, GPR annotation, bounds and executed flux. Spheres denote metabolites and octahedra denote reactions. Arrows follow the sign of the executed flux; inactive connections show a model direction. Some currency cofactors and most of the whole network are omitted for readability. Full equations and all 3,493 reaction fluxes are retained in the downloadable record/CSV. A WebGL failure leaves numerical tools and downloads usable.

## Reporter predictor

Choose five promoter identity codes from the frozen training library. These are categories, not measured promoter strengths. The input gene slots are PCK1, TAL1, TKL1, CDC19, PFK1. The output is the whole-well GFP slope over 6–12 hours, in fluorescence AU/h. Nutrient controls do not modify this predictor, since it has no validated nutrient features.

Use **Load an example design** or change individual promoter choices. **Change one promoter** cycles the first slot to the next allowed identity. Press **Predict the signal** to calculate a response and its interval. Changes after prediction are flagged until a new result is calculated. All three model choices and checkpoint downloads are available in the corresponding sections.

All three fitted baselines are available. The tree model stays the development-selected estimator. Ridge scored better on the accessed final cohort; the interface does not silently select a new confirmatory winner. Nominal 80% split-conformal intervals use the original 37-group calibration. They are not guaranteed under new studies, altered media or correlated batch shifts. Negative lower limits are not clipped or misrepresented as physically feasible fluxes. Checkpoint downloads preserve the original SHA-256 hashes.

## Runs, evidence and remaining scientific work

Each executed tool writes a new UUID-named record to runs/ui using exclusive file creation. It records validated inputs, result/status, software versions, source/model/checkpoint hashes, numerical claim field references, and evidence category. Failed executed tools are stored separately from invalid inputs or negative biological observations. Reloading a record does not execute a new run. User explorations stay local and are excluded from Git.

The app serves only on loopback, validates the Host/Origin for write requests, restricts tools and downloads, rejects nonfinite/out-of-range values and arbitrary file paths, and accepts no arbitrary Python or shell commands. This is a local research application, not a hardened multiuser hosted service.

The evidence page exposes one-study dataset counts, archived final metrics, QC failures, source decisions, replay limits and an explicit roadmap. No final-test labels are read by simulation or prediction tools, and the UI does not tune or retrain any model. Original source, data/split manifests, checkpoint weights, calibration and final scoring history remain unchanged.

The original three-source disagreement hypothesis remains blocked: no sufficiently aligned independent production/flux/pathway benchmark was established. The six selected HPLC designs cannot justify a broad titer predictor. Condition-matched thermodynamics/enzyme constraints, independent biological claim/route judgments, complete GEM curation, new-study evaluation and prospective experiments remain incomplete. The UI makes these gaps visible; it does not resolve them through visualization.

## Verification

```powershell
uv run --locked python -m pytest -q
# Optional browser integration tests, with the server already running:
uv sync --locked --group ui-dev
uv run --locked --group ui-dev python scripts/ui_smoke.py
uv run --locked --group ui-dev python scripts/ui_accessibility.py
```

The browser test uses installed Chrome with software WebGL and covers example settings, mode switching, stale-result notices, solver responses, exact envelope data, optional FVA, checkpoint/CSV downloads, history restoration, zoom, mobile navigation, and WebGL context recovery. The accessibility test checks both views and the keyboard-operated field guide. These tests establish software integration and automated accessibility findings. Machine-readable reports and the README preview are retained under `results/ui_guided`, with the earlier release records in `results/ui`. Add `--diagnostics` to either script to retain additional screenshots in the Git-ignored diagnostics directory. Use `--output-dir` to choose another report directory.

Both scripts accept `--url http://127.0.0.1:8766` when checking a separate test instance, so verification can use an isolated run notebook.
