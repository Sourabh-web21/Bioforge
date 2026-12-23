# Bioforge project continuity

For Bioforge research and development work, first read [the development roadmap](docs/roadmap.md) and [living progress tracker](docs/progress.md). Use the milestone/task IDs to relate the current task to the final objective.

- Follow the user's current direction and keep planned work connected to the relevant scientific milestone. Record significant changes in scope, assumptions, dependencies or priorities in the roadmap and the tracker's decision history.
- Update the tracker when starting work and when meaningful results are available. At the end of the development session, record the actual status, verified findings, evidence paths, any blockers, and the next concrete action. Retain prior execution history and report negative or incomplete results accurately.
- Refer to the existing validation reports, data/manifests and source evidence when assessing scientific progress. Use distinct evidence for software correctness, computational consistency and experimental validation.
- Preserve historical benchmark artifacts and scoring history. Place new scientific runs and their data, configuration, model, and result evidence in appropriate versioned locations as described in the roadmap.
- Use the committed `uv.lock` with the Python 3.14 series. Run project commands with `uv run --locked` and sync with `uv sync --locked --all-groups` for the full development environment. Record intentional dependency changes and their compatibility verification in the progress tracker.

The roadmap guides ongoing project development. The user's current request controls the work being undertaken.
