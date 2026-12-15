# Dataset decisions

The selected host is yeast because the verified source has matched promoter designs and experimental reporter measurements. The outcome is reporter slope, not product titer. This scope was frozen before model fitting in config.json. No suitable independent production benchmark was established.

The complete field-by-field audit is in [JSON](../data/dataset_decisions.json) and [CSV](../data/dataset_decisions.csv), including exact source, title, retrieval/version, license, checksum, background, conditions, counts, features, labels, units, missingness, replicates, provenance, overlap, role and limitations. Null means not assessed or unavailable, never a passing check.

| Resource | Role | Decision | Rationale |
|---|---|---|---|
| D01 | model structure | excluded from first measured benchmark; supporting lead only | Model structure, no experimental phenotype labels. Download URL returned 404; not required for selected yeast host. |
| D02 | model structure | excluded from first measured benchmark; supporting lead only | Repository of model structures, not measured outcomes. Not a separate independent dataset from its contained GEMs. |
| D03 | model structure | excluded from first measured benchmark; supporting lead only | Alternative model structure. Selected original study yeast 7.6 instead of silently substituting a newer reconstruction. |
| D04 | model structure | excluded from first measured benchmark; supporting lead only | Newer model structure, no measured design labels. Version compatibility with engineered strain not established. |
| D05 | descriptive context | excluded from first measured benchmark; supporting lead only | Potential central carbon flux benchmark, but no row-level strain/medium/reaction/unit alignment audited. Cannot validate yeast reporter or titer. |
| D06 | descriptive context | excluded from first measured benchmark; supporting lead only | E. coli proteomics supports abundance, not yeast reporter or product labels; no cross-study artificial joins. |
| D07 | descriptive context | excluded from first measured benchmark; supporting lead only | E. coli concentrations are neither flux nor production labels and are not compatible yeast concentration bounds. |
| D08 | descriptive context | excluded from first measured benchmark; supporting lead only | Different E. coli growth-condition study; RNA records cannot serve as yeast production labels. Same study as D09/D10. |
| D09 | descriptive context | excluded from first measured benchmark; supporting lead only | Different E. coli proteomics; may duplicate sample/study provenance in D08/D10; not an independent cohort. |
| D10 | descriptive context | excluded from first measured benchmark; supporting lead only | Same Caglar study as D08/D09, not three independent datasets. No aligned yeast outcome. |
| D11 | background knowledge | excluded from first measured benchmark; supporting lead only | Identifier reconciliation resource, not labels; no learned cross-study mapping used. Ambiguity must remain an error. |
| D12 | background knowledge | excluded from first measured benchmark; supporting lead only | Thermodynamic estimates with uncertainty, not measured production. Compatible concentrations/coverage not established. |
| D13 | descriptive context | excluded from first measured benchmark; supporting lead only | Conditional enzyme kinetic measurements, not aligned strain-design outcomes. No pooling across assay conditions. |
| D14 | descriptive context | excluded from first measured benchmark; supporting lead only | Strain descriptive context, not matched experimental target labels. |
| D15 | descriptive context | excluded from first measured benchmark; supporting lead only | Potential kinetics/flux support; no compatible row-level yeast screen audited. |
| D16 | descriptive context | excluded from first measured benchmark; supporting lead only | Unverified catalogue entry; exact dataset identity, license and measurement mapping unresolved. |
| ZP-RAW | training/development/calibration/final test in separate frozen genotype groups | selected for narrow retrospective reporter benchmark | Verified genotype-outcome linkage, repeat structure and raw time series; more suitable than unmatched E. coli modalities. Cannot establish product titer or cross-study prediction. |
| ZP-TITER6 | descriptive context | excluded from supervised titer benchmark | Only six selectively measured designs; insufficient independent groups for credible tuning/calibration/final test. Do not inflate count with replicates. |
| YEAST76 | model structure | selected for computational baseline | Original study version avoids unsupported newer-model substitution; library handles established solvers. |
| ART | background knowledge | method comparator only; not another independent measured cohort | Recommendation concept overlaps proposed work. Data study overlap must be audited; old pretrained weights and predicted outputs excluded. |

All 289,152 raw unit fields are blank. The verified measurement types, primary figure caption ZP-p22, source CSV headers, and the author's explicit minutes-to-hours conversion support fluorescence AU/h for this newly defined fixed-window target. It is not directly comparable to the paper's spline-derived normalized GFP synthesis rate. A fixed 6–12 h window supplies many observed timepoints without selecting per-strain maxima; it was not tuned against model scores. Static background offsets cancel in a slope; time-varying background and biomass effects remain limitations. No OD filtering excludes low observed outcomes. yp29 controls are conservatively excluded in full.

The notebook explicitly reports a background-subtraction error retained for reproduction. Bioforge does not execute the notebook or copy that correction. Another discrepancy: biosensor_val.csv has biosensor means five times those in Figure_3D_data.csv while HPLC means match. These records are mirrors with differing normalization, not independent observations, and neither is a production training set. The six HPLC titer designs remain descriptive; 24 repeats do not justify a split of 24 independent examples.

Primary passage ZP-p40 states library strains derive from CEN.PK2-1C. ZP-p48 also mentions promoter donor and sensor-development backgrounds, so species name or donor background cannot establish identity of each screened clone. The export tracks clone identity, not a complete lineage history. Exact per-well medium and oxygen-transfer records remain unavailable.


Additional source verification: the 17-page supplementary information PDF was text-extracted and relevant pages 8 and 17 were reviewed. Supplementary Figure 7 caption inconsistently mentions four technical repeats/standard errors and three biological repeats/standard deviations. The CSV has four values per strain. This disagreement remains unresolved; six selected designs remain descriptive and repeats are not promoted to independent production examples. The raw biosensor means differ by a factor of five between the repository and figure-source mirror, so these are not pooled.
