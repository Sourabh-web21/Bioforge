# Reproducibility

Execution host: Windows, Python 3.14.7, 16 logical processors. Free disk at inspection approximately 348 GB. CIM hardware memory query was denied; no GPU assumed or used. Environment and run hashes: results/frozen_training.json; complete packages: requirements.lock.txt. Scientific dependencies were installed in workspace-local .venv. Solver: GLPK via swiglpk. CPU-only, no paid APIs. Initial bounded download budget 500 MB and workspace budget 2 GB; scientific training does not use the optional PDF-rendering packages. Full first-run installs may take several minutes; analyses take minutes on this host. Library deprecation warnings are retained and not counted as biological failures.

Raw sources: data/acquisition.json, data/supplement_acquisition.json. Main study commit f95f7d103c4a9990446ad6ff7b1a883a0b11db07 and model commit ca4ac44ea8d4ab6f2cc42b227fbbf58e7d29a6dd. Raw files are never silently replaced. Sources include blocked iML1515 URL (404) and metadata failures; these are reported, not replaced with fabricated content. Raw acquired files are excluded from Git. The three small locally trained final checkpoints are included in results/checkpoints, as requested for sharing; their hashes and provenance are retained. Acquisition requires network access. This environment required an unsandboxed network permission for public downloads; no credentials were used.

From PowerShell in the repository:

```powershell
# If python resolves to the Store stub, use the installed interpreter:
& 'C:/Users/artis/AppData/Local/Python/pythoncore-3.14-64/python.exe' -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r requirements.lock.txt
& ./.venv/Scripts/python.exe scripts/acquire.py
& ./.venv/Scripts/python.exe scripts/references.py
& ./.venv/Scripts/python.exe scripts/supplements.py
& ./.venv/Scripts/python.exe -m bioforge all
& ./.venv/Scripts/memote.exe run results/yeast_model.xml --ignore-git --filename results/memote_bounded.json.gz --exclusive test_basic --exclusive test_reaction_charge_balance --exclusive test_reaction_mass_balance --exclusive test_detect_energy_generating_cycles --solver-timeout 10
& ./.venv/Scripts/python.exe -m pytest -q --junitxml=results/software_tests.xml
& ./.venv/Scripts/python.exe scripts/energy_check.py
& ./.venv/Scripts/python.exe scripts/pathway_plot.py
& ./.venv/Scripts/python.exe scripts/document.py
```

For a clean reproduction, use a fresh copy of the source tree with acquired data, rather than deleting an existing result history. Existing manifests refuse drift. Existing frozen training is reused only when code hash matches; final scoring returns cached results with verified prediction/label hashes. To develop new methods, use a separate versioned checkout/results directory and label this cohort as previously accessed; a new independent cohort is needed for confirmatory claims. The present CLI fixes data/results paths relative to the repository, so copying the project is the supported run isolation method. This is a limitation, not a mature experiment-tracking service.

Scripts do not execute downloaded notebooks, pickle weights or text instructions. Metadata catalogues retain unknown versions/licenses. Derived row provenance is in data/derived_replicates.csv. Split and data hashes are in data/split_manifest.json and derived_manifest.json. Preprocessing and estimators are serialized together with joblib. Use only locally produced trusted checkpoints. The final inference stage reads features and frozen calibration only; score is separate. No remote model/provider is invoked, so prompt/token costs are zero for the deterministic reasoning component; this does not describe the development assistant's own execution environment.

Software-only post-scoring correction: Windows CSV newline translation made the inference rerun byte-text comparison fail. Original training source is preserved in results/frozen_source_v1 and its digest matches the frozen training hash. The registered runtime patch changes only hash compatibility checks and idempotent output comparison. Checkpoint predictions match saved values within 2.85e-14 AU/h, with original prediction bytes, model weights, calibration, model selection and final scoring ledger unchanged. Exact source hashes and rationale are in results/runtime_compatibility.json; a regression test exercises rerun without altering artifacts. No test-outcome-driven scientific changes or retraining occurred.
