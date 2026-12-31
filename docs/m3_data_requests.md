# M3 experimental-data requests

Prepared December 31, 2026. Drafts only; no messages sent. The sender's identity and institutional affiliation have not been invented. Confirm recipients' current contact details and the sender before sending.

These requests target [M3-G1–G4](../data/m3_resolution_v1/gaps.json). A statement that records were not collected is useful evidence and must remain explicit. Supply spreadsheets or CSVs with units, culture/design IDs, sampling times, replicate IDs, missing-value definitions and source/reuse terms. Plotted averages alone may support limited comparisons but cannot recreate raw replicate measurements.

## Original production study

Recipient: Mary J. Dunlop and the authors of [Shin, South and Dunlop, 2022](https://doi.org/10.1021/acsomega.2c00483). Confirm the current correspondence address from the publisher or lab contact page before sending. No guessed address is supplied.

Subject: Data and assay clarification for the 81-profile Marionette limonene study

Dear Dr. Dunlop and colleagues,

We are developing Bioforge, a reproducible computational research project, and are evaluating a mechanistic E. coli limonene model against your 2022 study, “Transcriptional Tuning of Mevalonate Pathway Enzymes to Identify the Impact on Limonene Production in Escherichia coli.” We have the published PDF and the Table S2/S3 workbook. Could you share or point us to the following records, if available?

1. The calculation converting GC–MS peak areas/internal-standard values into the Table S2 mg/L column, including the limonene standard curve and any dilution or recovery corrections. Does that column refer to diluted vial, overlay, or culture-equivalent concentration?
2. Actual aqueous culture and dodecane volumes. The method mentions 5 mL cultures and a 1 mL overlay with 5 mL total volume. Which volume interpretation applies to the reported concentrations?
3. Whether 10 mg/L alpha-pinene describes the diluent stock or its final vial concentration, and how that basis enters the calculation.
4. Numeric OD600 or dry-biomass measurements linked to inducer profile, replicate and time, including the Figure S2 underlying observations and any study-specific OD-to-dry-weight calibration. Please clarify Figure S2's 10 micromolar medium IPTG label relative to the 100 micromolar main grid level.
5. Matched glucose/amino-acid consumption and oxygen uptake or transfer records under the production culture geometry, if collected.
6. Construct/strain identity and available sequence records for the actual production isolate, including confirmation of the Marionette-Wild background.
7. Pathway expression, protein abundance or activity measurements across induction conditions, if available, including any relevant calibration conditions.

Please indicate which quantities were not measured. We would retain the original units and provenance, cite the study, and respect any source-specific reuse conditions. We would also appreciate guidance on existing public repositories containing these records.

## Related dynamic model

Recipient: Kumar Selvarajoo, the corresponding author identified in the [2024 publisher article](https://doi.org/10.1038/s41540-024-00440-7). The saved publisher HTML lists `kumar_selvarajoo@bii.a-star.edu.sg`; confirm it is current before sending. Jasmeet Kaur Khanijou is also a relevant author of the [2025 metabolomics follow-up](https://doi.org/10.1007/s11306-025-02254-y).

Subject: Experimental fitting file and normalisation clarification for the published limonene COPASI model

Dear Dr. Selvarajoo and colleagues,

We are assessing your published limonene model for a separate, reproducible mechanistic benchmark in Bioforge. We obtained the publisher supplement and the public CBioOmics_COPASI repository at commit `5c2d78c73c6821859e33264bc48e76fdf0420f7d`.

The model's parameter-estimation task references `../../experimental_measurements/May_2023_avg_1stPhase.txt`. We could not locate this file in the repository snapshot, the nine fetched commits, the publisher supplement or the preprint supplement. Could you provide its public location or share the underlying experimental records, including replicate-level data and the mapping to COPASI species and sampling times?

We would also appreciate clarification of the following.

1. The exact meaning of micromol/L/g DCW for each intracellular and extracellular quantity, including the culture/extract/overlay volume basis and whether dry biomass is a concentration or total mass in that normalisation.
2. The dry-biomass trajectories and the calculation used to transform raw concentrations to model inputs. Does the model account for time-varying biomass dilution and normalisation?
3. The limonene assay calibration, dilution, recovery, initial inventory and reporting volume, plus substrate and extracellular metabolite trajectories.
4. Which data and samples were used for parameter fitting, topology refinement and final evaluation. In particular, do the 2024 model paper and the 2025 metabolomics paper reuse any of the same EcoCTs03/EcoCTs3 cultures or observations?
5. Source-specific reuse terms for the measurements and model files.

We would retain provenance, report limitations and cite the original work. If the named file has a newer replacement, please indicate its relationship to the model's saved parameter-estimation configuration.

## Record acceptance and next analysis

Keep received originals unchanged under a new versioned raw-data directory. Save permissions, source, checksum and retrieval date. Audit strain, culture conditions, units, replicate structure, missingness and overlap before fitting. Resolve reporting and normalisation explicitly. Define calibration and evaluation partitions before new fitting, and account for all previous label access. If only figures are available, any future digitisation must be labelled approximate figure-derived evidence and cannot be described as supplied raw records.
