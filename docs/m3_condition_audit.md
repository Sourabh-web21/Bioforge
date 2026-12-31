# M3 condition and measurement audit

December 30, 2026. M3.1, M3.3 and M3.4. Evidence version `m3_conditions_v1`, roadmap 1.7.

Current status update, December 31: the user requested full experimental-gap closure beyond this report's earlier computational acceptance. Roadmap 1.8 now tracks M3 as partial against that expanded target. The [resolution assessment](m3_resolution.md) adds an explicit measurement calculator, limited reference-strain curation and external growth checks. This report retains the earlier audit and computational completion decision as history.

The subsequent December 31 [public search](m3_evidence_search.md) adds separately versioned external MG1655 measurements and a related kinetic model. The original-cohort and measurement-bridge gaps documented here remain unresolved.

M3 is complete within the existing roadmap's computational scope, with a documented measured-validation gap. The condition audit identifies the available observations, checks preparation arithmetic and records which quantities remain unidentifiable. The implemented pathway and numerical experiments provide a reproducible conditional baseline. Experimental production accuracy and calibrated hybrid features remain open.

## Evidence coverage

The main limonene paper was recovered as full-text BioC XML through NCBI after earlier publisher/Europe PMC access failures. The primary workbook and supplementary PDF were rechecked against their pinned sources. The original Marionette sensor supplement was acquired and its genome-encoded parameter table was inspected visually. The previously acquired ART/PCAP example was screened for experimental context. The audit covers these sources and the source-linked article previews. It establishes the evidence available in the reviewed records.

The five required snapshots, URLs, byte counts and SHA-256 values are recorded in [sources.json](../data/m3_conditions_v1/sources.json). Original source terms and attribution are retained. Raw files remain under ignored `data/raw` paths. Source restoration validates pinned bytes and stops when remote content differs.

## Available measurements and remaining gaps

The study reports supplemented M9, glucose and casamino-acid percentages, and 48 hours of post-induction culture at 30 degrees C. Figure S2 plots OD600 at three times for selected conditions. The workbook supplies induction inputs and concentration/statistical outputs. A matched dry-biomass trajectory, OD-to-dry-mass conversion and uptake series were not identified in those files. Figure S2 also lists medium IPTG as 10 micromolar, whereas the primary induction grid uses 100 micromolar. Both statements are retained. [Limonene paper](https://doi.org/10.1021/acsomega.2c00483) · [Supplement](https://doi.org/10.1021/acsomega.2c00483.s001)

| Quantity | Supported interpretation | Remaining requirement |
|---|---|---|
| Nutrient supply | Recipe documents initial composition | Biomass-normalized consumption and uptake constraints |
| Oxygen | Agitation is documented | Transfer or uptake measurement under the actual culture geometry |
| Complex amino-acid supplement | Presence is documented | Composition and uptake contributions |
| Biomass | Limited OD plot | Profile-linked numerical trajectories and dry-mass calibration |
| Inducer response | External reporter parameters | Expression/activity calibration in the production system |
| Measured product | Source assay concentration | Reporting basis, recovery, initial inventory and volume corrections |

Each inherited uptake exchange is listed in [medium_alignment.csv](../results/m3_conditions_v1/run_006/medium_alignment.csv). Parent-model glucose and oxygen caps remain conditional modelling inputs. No empirical uptake range was assigned. Composition alone leaves a rate unidentified because consumption duration and biomass exposure also enter its definition.

The sensor supplement's Table 9 supplies genome-encoded Marionette-Wild reporter parameters in LB at mid-log growth. Its IPTG reporter uses PTac, while the production construct uses Ptrc. Parameters have expression units, RPU. The table's minimum-expression column uses a factor of 10^-3. A standard increasing Hill interpolation was evaluated only as a contextual diagnostic. [Sensor study and supplements](https://doi.org/10.1038/s41589-018-0168-3)

| Input | K, micromolar | Hill exponent | Minimum RPU | Maximum RPU |
|---|---|---|---|---|
| Ara | 43 | 1.7 | 0.0036 | 1.8 |
| Cho | 1900 | 2.0 | 0.0040 | 3.7 |
| Cuma | 22 | 2.3 | 0.0036 | 7.6 |
| IPTG | 190 | 1.7 | 0.0083 | 2.6 |

At the production study's three doses, the reference Cho interpolation spans about 0.00656–0.24338 RPU. These values illustrate why a low/medium/high label cannot establish a calibrated pathway capacity. The [diagnostic output](../results/m3_conditions_v1/run_006/reporter_context_diagnostics.csv) is explicitly labelled as external reporter interpolation. It supplies no reaction bounds.

The acquired ART example describes DH1 production in EZrich and a 24-hour sampling column. Its protein and OD measurements belong to another experimental population and occur after induction. They remain excluded from the frozen task's pre-induction inputs. The related PCAP work uses quantitative proteomics to guide pathway engineering, but it does not identify activity calibration for our selected cohort. [PCAP article](https://doi.org/10.1016/j.ymben.2014.11.011)

## Assay arithmetic and identifiability

The published preparation describes 50 microliters of sample plus 450 microliters of diluent containing an internal standard. The method also describes culture and overlay volumes with an interpretation ambiguity. The audit preserves the reported concentrations. [GC-MS methods](https://pubs.acs.org/doi/pdf/10.1021/acsomega.2c00483?download=true#page=6)

Three conditional calculations are recorded.

- Additive sample/diluent volumes imply nominal tenfold dilution. The target may already incorporate a correction.
- If the stated 10 mg/L standard refers only to the diluent stock, and the sample contains none, its concentration after mixing would be 9 mg/L. Clarification is needed before interpreting a discrepancy with a final-vial reference.
- One milliliter of overlay divided by five milliliters of culture gives 0.20. Interpreting five milliliters as total volume gives four milliliters of culture and a ratio of 0.25. These represent alternative readings of the preparation.

These are preparation checks. They were not applied as corrections to any benchmark label.

The dimensional measurement bridge is recorded symbolically. Let q be net extracellular formation in mmol/gDW/h, X dry biomass in gDW/L and V culture volume in liters. Newly formed mass is molecular weight in mg/mmol multiplied by the time integral of q times X times V. The integration therefore yields mg.

To obtain a physical vial concentration, newly formed mass must be combined with its recovered fraction and any retained initial product inventory, then divided by overlay volume and dilution factor. Comparison with Table S2 additionally requires the author's reporting transformation. These quantities remain unidentified in the reviewed evidence. Scaling q upward and biomass exposure downward by the same factor preserves the mass prediction. A measured endpoint alone therefore cannot identify both. No mechanistic mg/L prediction, fitted flux cap or empirical uncertainty interval was derived from these missing inputs.

## Completion decision and verification

The roadmap already permits completion with a measured-accuracy assessment or a documented evaluation gap. This audit provides the latter, alongside the existing numerical baseline and route assessment. The acceptance criterion was retained. M3.1 and M3.4 close within the conditional representation and explicit assumption scope. M3.2 has executed model consistency, pathway envelope, FVA and control evidence. M3.3 closes as a documented evaluation gap. M3.5 remains an optional deferred extension. Experimental validation and M4.2 remain outstanding dependencies.

The canonical [audit run](../results/m3_conditions_v1/run_006/audit.json) and `run_007` reproduce source checks, preparation arithmetic, medium alignment and reporter diagnostics. Earlier audit runs retain development history. Tests check dilution and standard bases, reporter scaling and half-saturation, invalid inputs, explicit unidentified rates and protected output publication. The complete suite has 64 passing tests. Final preservation checks and commands are in [verification.json](../results/m3_conditions_v1/verification.json). Dependencies, model artifacts and the previously scored production evaluation retain their historical records.

```powershell
uv sync --locked --all-groups
uv run --locked python -m bioforge.condition_audit --restore-sources
uv run --locked python -m bioforge.condition_audit --output results/m3_conditions_v1/reproduction_008
uv run --locked python -m pytest -q
```

## External evidence and subsequent work

No user input is required to complete this audit. Author-provided records or a laboratory collaboration would be needed to establish experimental calibration. Useful records would include the Table S2 concentration calculation, culture/overlay volumes, recovery/calibration measurements, profile-linked OD/dry-mass trajectories, substrate consumption, oxygen measurements and expression/activity data for the actual construct.

No external messages were sent. The existing assay labels retain their source basis. Hybrid development needs an eligible calibration and evaluation plan accounting for the accessed final cohort. M5 pathway/evidence work and M7 integration of the evaluated production predictor can proceed independently within their stated scopes.
