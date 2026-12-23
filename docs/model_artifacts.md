# Saved final models

All three locally trained, final fitted checkpoints are included in this repository. They predict the whole-well GFP reporter slope over 6–12 hours, in instrument arbitrary fluorescence units per hour (AU/h).

| File | Contents | Role |
|---|---|---|
| [mean.joblib](../results/checkpoints/mean.joblib) | Fitted encoder and training-mean estimator | Trivial comparison baseline |
| [ridge.joblib](../results/checkpoints/ridge.joblib) | Fitted encoder and regularized linear estimator | Interpretable additive baseline |
| [trees.joblib](../results/checkpoints/trees.joblib) | Fitted encoder and 128-tree ExtraTrees ensemble | Selected using development evaluation before final scoring |

The trees checkpoint remains the development-selected model. Ridge achieved lower error on the final cohort; the selection was not changed after seeing those outcomes. Each estimator was fitted on 175 development genotype groups. The 37 calibration groups set interval radii, and the 38 final-test groups were reserved for controlled scoring. These are fitted final checkpoints, not newly retrained models using the final labels.

Checkpoint SHA-256 hashes, exact package versions, selected model, and original training source hash are recorded in [frozen_training.json](../results/frozen_training.json). Prediction interval radii are stored separately in [calibration.json](../results/calibration.json). The original training code is preserved in [frozen_source_v1](../results/frozen_source_v1), with the later software-only Windows rerun correction documented in [runtime_compatibility.json](../results/runtime_compatibility.json).

Synchronize the pinned environment from the repository root, then open a Python session with UV to load a trusted local checkpoint.

```powershell
uv sync --locked
uv run --locked python
```

```python
import joblib
import pandas as pd

model = joblib.load("results/checkpoints/trees.joblib")
design = pd.DataFrame([{
    "p1": "01", "p2": "07", "p3": "13", "p4": "19", "p5": "25"
}])
predicted_reporter_slope = float(model.predict(design)[0])
print(predicted_reporter_slope, "AU/h")
```

This example illustrates inference inputs; it is not an experimental validation of that design. Preserve promoter slots as strings and in the specified order. The checkpoint includes the fitted encoder, so inference must not refit preprocessing. Load only trusted joblib files because deserialization can execute Python code.

These models have limited retrospective validation in one yeast study. They do not estimate tryptophan titer, production yield, fermentation productivity, or outcomes in a new host or medium. Read the [model card](model_card.md) and [validation report](validation_report.md) before interpreting predictions. Raw acquired datasets and the local virtual environment are excluded from Git; acquisition scripts and source/checksum manifests are provided.
