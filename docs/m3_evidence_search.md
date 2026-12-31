# Public search for M3 calibration measurements

Completed December 31, 2026. Outstanding M3 experimental-calibration and M4.2 dependencies.

Subsequent work is recorded in the [M3 resolution assessment](m3_resolution.md). It checks additional publisher/preprint and GitHub sources, implements the explicit measurement calculation and limited strain curation, and evaluates the external growth means without fitting. The broader user-requested M3 evidence target remains partial.

The search recovered an independent MG1655 growth workbook, published glucose-uptake measurements and a related dynamic limonene model. These sources provide external reference evidence. Exact calibration records for the original 81-profile Marionette experiment remain unlocated in the public sources checked.

## Recovered evidence

| Source | Verified content | Applicability |
|---|---|---|
| Nev et al., 2021, author dataset version 3 | B4_Fig.xlsx contains 12 growth series, 876 observations, 73 times per series, 20-minute spacing through 24 h | MG1655 at 30 degrees C, different medium/glucose levels and microplate conditions. Source cell-density units retained. |
| Harder et al., online 2017, volume dated 2018 | Table 3 reports wild-type MG1655 at 30 degrees C with glucose uptake 4.36 ± 0.27 mmol/gDW/h and growth 0.36 ± 0.01 per hour | External minimal-medium experiment with 4 g/L glucose and specified precultures. Condition alignment is required before treating it as a production-model constraint. |
| Khanijou et al., 2024 | Publisher DOCX and a commit-pinned COPASI model with 55 species and 56 reactions | Related MG1655/pJBEI-6409 experiment, distinct regulation, medium, volume and sampling period. |

The growth workbook was recovered through the public versioned Figshare API after the paper's share link returned an empty HTTP 202 response. Its bytes match the publisher's supplied MD5. The four condition headers are preserved as the source numbers. Series-block IDs are inferred from repeated time resets and are recorded as such. The paper describes OD-to-CFU calibration. A conversion to gDW is unavailable for our production experiment. [Growth paper](https://doi.org/10.1371/journal.pcbi.1008817) · [Author dataset version 3](https://doi.org/10.6084/m9.figshare.13193600.v3)

The measured uptake table was recovered from an institutional primary-paper PDF after the publisher returned HTTP 403. Page 5, Table 3 was rendered and visually inspected. The reported plus/minus values and preculture label are retained. No confidence-interval interpretation was inferred. This observation gives a context-specific measured reference for future sensitivity or alignment work. [Institutional primary PDF](https://pure.mpg.de/rest/items/item_2479009_14/component/file_2514990/content)

## Related model and its missing measurements

The 2024 limonene study reports time-series metabolomics and provides model code. Its experiment uses 50 mL cultures, 30 degrees C, 220 rpm and 25 micromolar IPTG, with sampled times through eight hours. These conditions differ from the selected Marionette task. [Primary study](https://doi.org/10.1038/s41540-024-00440-7)

The downloaded model is pinned to commit `5c2d78c73c6821859e33264bc48e76fdf0420f7d`. Its parameter-estimation configuration references `../../experimental_measurements/May_2023_avg_1stPhase.txt`. That file is absent from the four-file repository snapshot and the nine fetched commits. The DOCX contains isotope conversion factors and rate-law/parameter tables, with no embedded spreadsheets or chart-data parts. Fitted parameters and model initial conditions retain their source meaning. They do not establish measured uptake or activity for the Marionette cohort. The raw COPASI unit attributes are preserved for review. No downloaded code or model was executed. [Pinned model repository](https://github.com/heeyanting93/CBioOmics_COPASI/tree/5c2d78c73c6821859e33264bc48e76fdf0420f7d)

This source is a candidate for a separately audited independent mechanistic study. Access to its referenced measurements and a unit/normalisation assessment would be needed before reproducing its fit or using it for validation.

## Original-study and repository checks

The publisher and BioStudies inventories expose the original PDF and XLSX supplements. A workbook inspection found two visible sheets, no embedded parts or defined names, and 164 formulas confined to aggregation columns J/K. No original peak-area-to-concentration calculation or matched biomass/uptake time series was recovered there. The lab publication entry links the paper PDF. The returned public lab GitLab catalog has 15 projects, with no limonene-specific project identified from the returned names/descriptions. This inspection does not cover private repositories or every file in every project. [Original study](https://doi.org/10.1021/acsomega.2c00483) · [Lab publications](https://www.dunloplab.com/publications) · [Public lab repository group](https://gitlab.com/dunloplab)

Related imaging and perillyl-alcohol studies were also reviewed. Their backgrounds, assays and culture conditions differ. A reported OD-to-dry-weight conversion from the latter was retained as context without transfer to MG1655. An iGEM project reuses the original limonene data and fitted surrogate surfaces, so it supplies secondary reuse evidence. [Imaging study](https://doi.org/10.1002/advs.202203887) · [Perillyl-alcohol study](https://doi.org/10.1002/elsc.202100135) · [iGEM methods](https://2025.igem.wiki/imperial/Model)

## Artifacts and verification

[Source manifest](../data/m3_evidence_search_v1/source_manifest.json) records 16 source files with URLs, byte counts and SHA-256 values. Raw sources remain under ignored `data/raw/m3_evidence_search_v1`, with original source terms retained. The dataset metadata has null license fields, which are recorded without assigning new terms. [Findings](../data/m3_evidence_search_v1/findings.json) and [search log](../data/m3_evidence_search_v1/search_log.json) record applicability, search coverage and access failures.

The [inspection result](../results/m3_evidence_search_v1/run_001/inspection.json) records workbook structure, model references and source-specific measurements. [Extracted external growth records](../results/m3_evidence_search_v1/run_001/external_MG1655_growth.csv) retain source row/column provenance, units and inferred series-block IDs. All values were checked for finiteness and nonnegativity. Time ordering, coverage and source headers were verified. A repeated execution reproduced the records. Final checks are in [verification.json](../results/m3_evidence_search_v1/verification.json).

```powershell
uv run --locked python -m scripts.inspect_m3_sources --output results/m3_evidence_search_v1/reproduction_003
```

The inspector uses source snapshots at the manifest paths. It validates checksums before extraction and protects existing output directories. Earlier model and scoring artifacts retain their evidence history. This session performed source inspection and structured extraction without model fitting, parameter transfer or new final scoring.

## Remaining access requirement

For the original experiment, exact-cohort biomass/uptake/activity and assay calculation records are still needed. For the related 2024 study, the named fitting-data file is the most specific unresolved acquisition target. Author-provided records may resolve these gaps. No external messages were sent. The public search cannot establish whether unpublished or private records exist.

The next concrete action is to obtain the related study's referenced fitting data and clarify its unit/biomass normalisation, then assess a separate independent benchmark. The recovered growth and uptake sources can support a future background-condition assessment. The original cohort remains a fixed, already-scored benchmark.
