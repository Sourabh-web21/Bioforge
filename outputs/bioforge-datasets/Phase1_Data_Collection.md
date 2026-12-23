# Bioforge biological data collection, phase 1

**Audit completion update (2026-12-22).** This file preserves the initial acquisition record. M1 subsequently acquired the publisher-verified limonene dataset and its metadata, audited all 29 acquired files, and froze the selected benchmark. See the [M0–M1 completion report](../../docs/m0_m1_report.md), [source inventory](../../data/production_v1/source_inventory.json) and [frozen protocol](../../data/production_v1/protocol.json) for the current authoritative decisions and counts.

Collected on 2026-12-22. The raw files are stored locally in `data/raw/phase1/`. The [acquisition manifest](phase1_acquisition.json) records individual download URLs, provenance, timestamps, byte counts, SHA-256 checksums and failed requests. Raw files follow the repository's existing Git exclusion. Dataset reuse terms and eligibility for training still require a file-level review.

## Acquired production datasets and experimental evidence

| Source | Local files | Role and limitations |
|---|---|---|
| [Oyetunde et al., 2019](https://doi.org/10.1371/journal.pone.0210558) | `Oyetunde/S1.xlsx`, `Oyetunde/Oyetunde_et_al_data.xlsx` | E. coli production data; the publisher supplement contains a source list and empty template. The populated workbook was obtained from a [third-party mirror](https://github.com/adfdzly/ml-batch-fermentation), with 1,209 non-header rows in its data sheet. The original linked file returned HTTP 403. Verify the mirror against the original study before fitting models. |
| [ART experimental tutorial](https://art.lbl.gov/tutorials) | `ART/Limonene_data_for_ART.csv` | 330 data rows; experimental limonene benchmark. Audit design identities, measured outcomes, repeats and units. |
| [NOMAD yeast production study](https://doi.org/10.5281/zenodo.15721286) | `NOMAD/` | Published experimental biomass, glucose and p-coumaric acid time-series tables, reaction metadata and model scaffold. Time points and related culture records need grouping. |
| [ELISER strain design database](https://github.com/emarquezz/ELISER-StrainDesignDB) | `ELISER/ELISER_DB_v3.csv` | 15,798 literature records. Candidate source for reported host/product associations and intervention evidence; verify the source articles before treating an association as a measured outcome. |
| [LASER database paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5779719/) | `LASER/parsed_LASER_DB.json` | Parsed mirror distributed by ELISER. The underlying publication reports 622 designs. The mirror's condition, genotype and quantitative outcome coverage needs inspection. |

## Acquired metabolic models and genomes

| Organism or model | Local files | Source |
|---|---|---|
| E. coli K-12 | `BiGG/iML1515.json`, `BiGG/iJO1366.json`, `NCBI/Ecoli_K12_GCF_000005845.2.zip` | [BiGG](https://bigg.ucsd.edu/models/iML1515), [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000005845.2/) |
| S. cerevisiae | `BiGG/iMM904.json`, `yeast-GEM/yeast-GEM.xml`, `NCBI/Yeast_S288C_GCF_000146045.2.zip` | [Yeast-GEM](https://github.com/SysBioChalmers/yeast-GEM/tree/v9.1.1), [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000146045.2/) |
| P. putida KT2440 | `BiGG/iJN1463.json`, `NCBI/Pputida_KT2440_GCF_000007565.2.zip` | [BiGG](https://bigg.ucsd.edu/models/iJN1463), [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000007565.2/) |
| B. subtilis 168 | `BiGG/iYO844.json`, `NCBI/Bsubtilis_168_GCF_000009045.1.zip` | [BiGG](https://bigg.ucsd.edu/models/iYO844), [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000009045.1/) |
| L. lactis | `BiGG/iNF517.json` | [BiGG](https://bigg.ucsd.edu/models/iNF517) |
| Y. lipolytica | `Yarrowia/iYali.xml` | [Yarrowia GEM](https://github.com/SysBioChalmers/Yarrowia_lipolytica_W29-GEM) |

The BiGG catalogue (`BiGG/models.json`) contains 108 model entries. The EMBL CarveMe catalogue (`EMBL/model_list.tsv`) indexes thousands of draft bacterial models. These indexes enable subsequent targeted selection. Individual model curation and compatibility with the intended experimental strain and medium remain to be established. The four NCBI archives were checked for genome FASTA files.

## Identifier standardization resources

The [ModelSEED database](https://github.com/ModelSEED/ModelSEEDDatabase) archived compound and reaction alias tables were acquired in `ModelSEED/`, with 95,614 compound alias rows and 120,344 reaction alias rows. They are useful for reconciling identifiers, subject to checking ambiguous mappings and version differences.

Additional sources for future work are [MetaNetX/MNXref](https://www.metanetx.org/), [UniProt proteomes](https://www.uniprot.org/help/proteome), [NCBI Datasets](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/how-tos/genomes/download-genome/), and the [E. coli Metabolome Database](https://ecmdb.ca/downloads).

## Outstanding high-value sources

| Source | Value | Access status |
|---|---|---|
| [MCF2Chem](https://mcf.computbiol.com/downloads.html) | Publication reports 8,888 production records, 1,231 chemical products and 590 microbial cell factories. | Official storage returned HTTP 502; legacy download attempts returned 404. |
| [CeCaFDB](https://pmc.ncbi.nlm.nih.gov/articles/PMC4383945/) | Central carbon metabolic flux distributions for comparison with FBA. | Source identified; current bulk data access not verified. |
| [Schmidt E. coli proteomics (PXD000498)](https://proteomecentral.proteomexchange.org/ui?pxid=PXD000498) | Quantitative protein abundance across 22 conditions. | Repository identified; attempted sample-metadata URL returned 404. |
| [Experiment Data Depot](https://edd-docs.jbei.org/) | Published experimental data and metadata from JBEI and Agile BioFoundry. | Study-level selection and acquisition pending. |
| [Neural-mechanistic hybrid metabolic modelling](https://doi.org/10.5281/zenodo.8056442) | Experimental growth and mechanistic ML benchmark. | Archive metadata request timed out. |
| [Full NOMAD archive](https://doi.org/10.5281/zenodo.15721286) | Full strain-design study with experimental and model context. | Selected GitHub tables acquired; full Zenodo archive metadata request timed out. |

## Next integration step

Create a common record format containing study ID and citation, organism taxonomy and strain/assembly, parent strain and intervention identity, conditions, product identifier, outcome kind, original value and unit, standardized value and unit, replicate or design ID, measurement time, model version, and provenance. Verify missingness and distinguish independent designs from measurements of the same design. Preserve original quantities and match only compatible model and experimental records. The Oyetunde workbook is a promising first production benchmark once its mirror provenance and study-group leakage risks have been audited. The current acquisition has not trained or validated a new predictor.
