# Alternative public-data approaches for M3

December 31, 2026. M3.1/M3.3/M3.4, roadmap 1.9. Four routes were assessed under the user's direction. Full mechanistic production validation remains unresolved. The previous [resolution assessment](m3_resolution.md) and original benchmark history are retained.

## Matched endpoint evidence and exact overlap

The EDD publisher example ZIP was recovered through Figshare's DOI-linked API. Its 253,359 bytes match publisher MD5 `940d821da422265184c245236460ef06`. It has eleven members, including culture metadata, PCAP measurements, a separate FBA example and notebooks. Metadata specify CC BY-NC 4.0. Downloaded notebooks were inspected as JSON and never executed. The unnecessary 155 MB video archive was skipped. [Primary EDD paper](https://doi.org/10.1021/acssynbio.7b00204), [publisher dataset](https://doi.org/10.1021/acssynbio.7b00204.s002)

One-to-one joins recover thirty DH1 culture endpoints with product, OD and nine pathway-protein measurements at 24 hours. The CSVs omit protein/concentration unit metadata; the existing ART export labels product mg/L without resolving its reporting volume. Endpoint proteins are post-induction measurements, not automatically eligible pre-induction inputs.

After explicit punctuation normalisation of culture IDs, every one of the 330 assay values matches existing ART records exactly. The maximum absolute difference is zero. These are primary-source corroboration, not newly independent validation records. The complete overlap comparison is saved.

## Separate substrate time courses

The archive also supplies seven glucose/acetate/OD times for each of BW1 and arcA, producing fourteen records and twelve conditional log-OD interval growth rates. These are different cultures from the limonene population. Their measurements cannot be joined to PCAP to manufacture paired production data. The auditor rejects duplicate IDs and mismatched culture coverage.

The concentration units and OD/dry-mass calibration are incomplete in these workbooks, so uptake was not converted to mmol/gDW/h. Apparent log-OD growth assumes stable OD/biomass proportionality. The notebook references `BW1 (1).sbml`, absent from the example archive. This remains a possible separate growth task.

## Production-paper arithmetic and proteomics methods

The gram-scale study supplies BL21(DE3)/pJBEI-6410 experiments, plotted trajectories, phase volumes and a study-specific OD/CDW coefficient. PDF pages 4, 8 and 9 were rendered and visually checked. Numeric replicate trajectories were not recovered. Under explicit assumptions of 80 mL culture, 20 mL overlay, complete consumption of 5 g/L substrate and already dilution-corrected organic concentrations, calculated yields are 0.181657 and 0.282422 g/C-mol. Reported yields are 9.3 and 14.2, about fifty times larger. This does not identify the cause: dilution, reporting basis or another transformation may be involved. No labels were corrected or adopted as model targets. [Primary gram-scale paper](https://doi.org/10.3390/molecules25081881)

The carvone paper's XLSX is an MRM peptide-transition method; its DOCX covers constructs and protein/conversion methods. Its raw-proteomics accessions concern a different limonene-conversion/carvone task. These sources do not directly provide our missing matched production time course or activity calibration. No bulk spectra were downloaded. [Primary carvone study](https://doi.org/10.1038/s41598-021-01469-y)

## Artifacts and actual status

Eleven snapshots have [URLs, byte counts and hashes](../data/m3_alternatives_v1/sources.json), with publisher MD5 for EDD files. NCBI returned HTTP 429 for the gram-scale XML request; the publisher PDF was recovered instead. Raw sources remain local under ignored data/raw with their original terms.

[Run_002](../results/m3_alternatives_v1/run_002/inspection.json) and repeated run_003 contain the joined endpoints, separate time courses, apparent growth diagnostics and overlap table. Run_001 preserves history before an output-key spelling correction. [Decisions](../data/m3_alternatives_v1/decisions.json) and the [conditional assay check](../data/m3_alternatives_v1/assay_basis_check.json) record exclusions and assumptions. The full suite passed 80 tests with two existing SWIG warnings. Source integrity, repeats and archive preservation are recorded in [verification.json](../results/m3_alternatives_v1/verification.json). These are software/data-audit findings, not experimental mechanistic accuracy.

```powershell
uv run --locked python -m scripts.inspect_m3_alternatives --output results/m3_alternatives_v1/reproduction_004
uv run --locked python -m pytest -q
```

Figure-derived validation would first require a defensible interpretation of the 2020 assay basis and a compatible strain/model assessment. Digitisation cannot resolve an unknown reporting transform. Full original-cohort closure still requires the four [registered inputs/evidence requirements](../data/m3_resolution_v1/gaps.json). Author-supplied or newly measured records remain necessary if compatible evidence cannot be obtained publicly. No messages, model fitting, dependency changes, label corrections or final scoring occurred.
