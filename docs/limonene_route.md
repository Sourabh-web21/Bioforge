# E. coli limonene pathway extension

December 30, 2026. M3.1 route deliverable and scoped M3.2/M3.4 calculations. Model version `iML1515_limonene_route_v1`.

Current status update, December 31: [roadmap 1.8](roadmap.md) reopens full M3 evidence closure at the user's request. The [resolution assessment](m3_resolution.md) adds a separately versioned reference-genotype derivative and external growth checks. Full selected-task validation remains partial. The v1 results and earlier decisions below are preserved historically.

The subsequent [condition audit](m3_condition_audit.md) closes M3 within its computational scope using the existing documented-gap acceptance criterion. This report retains the pathway execution's earlier status and open measurements as recorded. Experimental calibration and hybrid eligibility remain unresolved.

The nine named pathway functions are implemented as a versioned, balanced stoichiometric extension of the registered parent iML1515 model. A secretion objective, growth-retention scenarios, explicit flux-cap inputs, production envelope, FVA and control experiments are available. The resulting calculations establish conditional biochemical and numerical feasibility. Experimental uptake, expression-dependent capacity and concentration accuracy remain unresolved, so the overall M3 milestone remains partial.

## Source evidence

The publisher's supplementary PDF was recovered through Figshare file 35315746, version 1 of DOI 10.1021/acsomega.2c00483.s001. Its 358,729 bytes match the publisher MD5 `d6125b6ba695d21c497a47b5918b88e3`. Table S1 identifies the production plasmid and its modified derivative. Note S1 provides promoter and pathway sequences. Pages S4, S5 and S8 were rendered and visually reviewed. The supplement labels the downstream promoter Ptrc. Some indexed figure descriptions rendered this as Ptet. The sequence-bearing supplement governs the annotation used here. Its `hgms` heading is retained as a source label for HMGS. [Publisher supplement](https://doi.org/10.1021/acsomega.2c00483.s001)

The LS coding block on page S8 translates to 543 amino acids plus a terminal stop. It matches 542 of 543 positions in the PDB 2ONG reference. Position 540 is alanine in the extracted supplement sequence and glutamate in the PDB reference. The comparison supports representing the 4S enzyme function by similarity. The variant's activity and selectivity have not been independently established here. The assay column continues to have unspecified stereochemistry. Raw reference snapshots and the translation hash are recorded. [PDB 2ONG](https://www.rcsb.org/structure/2ONG)

KEGG snapshots supply the nine reaction definitions and five unique new compound identities. The protonation conventions were adapted explicitly to agree with the parent model. Every reaction was checked against its KEGG nonproton stoichiometry and then checked for elemental and charge balance. Each source URL, byte count, SHA-256 and scope is recorded in [sources.json](../data/limonene_route_v1/sources.json). Raw snapshots remain under ignored `data/raw/limonene_route_v1`. The restore command verifies pinned bytes and refuses changed remote content.

## Reaction specification

| Added function | Reaction ID | Reaction evidence | Planned transcriptional input |
|---|---|---|---|
| Acetyl-CoA acetyltransferase | BF_ATOB | KEGG R00238 | Ara |
| HMG-CoA synthase | BF_HMGS | KEGG R01978, biosynthetic direction | Cho |
| NADPH-dependent HMG-CoA reductase representation | BF_HMGR | KEGG R02082, reductive direction | Cuma |
| Mevalonate kinase | BF_MK | KEGG R02245 | IPTG |
| Phosphomevalonate kinase | BF_PMK | KEGG R03245 | IPTG |
| Diphosphomevalonate decarboxylase | BF_PMD | KEGG R01121 | IPTG |
| IPP/DMAPP isomerase | BF_IDI | KEGG R01123 | IPTG |
| Geranyl diphosphate synthase function | BF_GPPS | KEGG R01658 | IPTG |
| 4S-limonene synthase representation | BF_LS | KEGG R02013 | IPTG |

The NADPH representation is supported by the study's pathway discussion and KEGG R02082. Enzyme donor species and measured kinetic parameters are unassigned. Forward biosynthetic directions were selected for the added copies, with reversible isomerization. Thermodynamic feasibility under actual intracellular concentrations remains unassessed. The [route specification](../data/limonene_route_v1/route.json) contains the exact coefficients, formula/charge assignments, reaction references and limitations. [Study paper](https://doi.org/10.1021/acsomega.2c00483) · [HMGR reaction](https://www.kegg.jp/entry/R02082) · [Limonene synthase reaction](https://www.kegg.jp/entry/R02013)

The complete added route consumes six acetyl-CoA, six ATP, four NADPH and two water molecules per model limonene molecule. It produces six CoA, six ADP, four NADP, two inorganic phosphate, two diphosphate and two carbon dioxide molecules. Internal pathway intermediates cancel exactly. The combined reaction is elementally and charge balanced under the documented model conventions.

Six compartment-specific metabolites were added, including cytoplasmic and extracellular limonene. Nine enzyme reactions plus transport and secretion add eleven reactions. The extended model contains 2,723 reactions, 1,883 metabolites and 1,525 gene identifiers. The nine added GPR identifiers are functional plasmid labels linked to the source headings. They do not assert reference-genome locus identities. All original native reaction equations, bounds and GPRs were preserved and checked.

## Explicit model assumptions

The transport reaction represents zero-energy removal from the cytoplasm to an extracellular pool, followed by irreversible secretion. Extraction into dodecane, recovery, volatility, toxicity and actual transport capacity remain outside this representation. The model exports one limonene stereoisomer function. Enzyme side products are omitted.

The parent model's default glucose uptake cap is 10 mmol/gDW/h and oxygen cap is 1,000 mmol/gDW/h. These are model defaults. Scenario caps restrict them. The study's medium composition and rpm have not been converted into uptake rates. All added forward reactions have a technical upper bound of 1,000 mmol/gDW/h. These bounds permit a feasibility calculation and carry no measured enzyme-capacity interpretation.

Each scenario first maximizes growth under its supplied flux constraints, then retains the requested fraction of that scenario's maximum growth while maximizing secretion. The optional enzyme caps are explicit reaction flux limits in mmol/gDW/h. Planned inducer concentrations are rejected as unknown scenario fields. No inducer-to-capacity calibration is inferred.

Native ACACT1r, IPDDI and DMATT remain alongside added functions. Flux may be carried by either equivalent copy, so the decomposition among copies is not identifiable from stoichiometry alone. A zero plasmid-copy flux or knockout does not establish that the corresponding biological enzyme is dispensable.

## Executed results

The canonical [assessment](../results/m3_route_v1/run_003/assessment.json) and [production envelope](../results/m3_route_v1/run_003/production_envelope.png) use GLPK and the published parent medium. At 50% growth retention, the conditional maximum export is about 1.964709 mmol/gDW/h with growth about 0.438504 per hour. These numbers are model fluxes. Conversion to the study's reported mg/L requires biomass-time, assay volume and recovery information.

| Calculation | Result |
|---|---|
| Nine enzyme reactions and transport balance | All pass elemental and charge checks |
| Combined pathway balance | Pass, all internal intermediates cancel |
| Default-medium export at zero growth retention | About 3.848769 mmol/gDW/h |
| Export at 100% maximum growth retention | Approximately zero within numerical tolerance |
| Native MEP blocked at DXPRIi | Positive growth and about 1.961032 mmol/gDW/h export at 50% retention |
| Added HMGS blocked, native MEP retained | About 1.895447 mmol/gDW/h export at 50% retention |
| Both precursor routes blocked | Approximately zero growth and export within numerical tolerance |
| LS blocked | Zero export |
| Export transport blocked | Zero export |
| Carbon-free product screen | Zero export |
| Closed-boundary ATP screen | Zero ATP maintenance flux |
| Uptake grid | Eleven optimal scenarios and one infeasible scenario |

The infeasible uptake case has glucose cap 1 and oxygen cap 0, retaining the parent maintenance requirement. Infeasibility is reported explicitly. Sensitivity to six hypothetical HMGS flux caps was also recorded with native MEP blocked. None of these caps was fitted to observed production.

The native MEP bypass means an upper-MVA block can leave production possible. This is a material limitation for interpreting induction effects or producing hybrid features. A fitted biological model would additionally need evidence for expression capacities, burden and competing native fluxes.

All evaluated optimal growth and production solutions passed the existing 1e-7 mass-balance and reaction-bound tolerance. Selected pathway FVA used 90% of maximum secretion with a 50% growth floor. Saved JSON and SBML models were reloaded and reproduced the unrestrained export optimum within 1e-6. Repeated runs reproduced the semantic model fingerprint and production envelope. The [verification record](../results/m3_route_v1/verification.json) records the full regression result, historical artifact checks and numerical comparisons.

## Diagnostic history

The first isolation control in `run_001` blocked DXPS. Inspection showed that its DXP product also supplies native vitamin synthesis through PDX5PS and THZPSN3. This intervention confounded the intended precursor-route comparison and prevented growth. The control was corrected to block DXPRIi, the next MEP-specific step, while retaining DXP supply. `run_001` remains a diagnostic artifact. `run_002` contains the corrected biological control. `run_003` includes atomic source-restoration publication, and `run_004` repeats the current execution for reproducibility.

The source paper's indexed full-text download remains unavailable through the earlier Europe PMC endpoint. Its separate publisher supplement was recovered, checksummed and inspected. The supplementary LS sequence differs at one position from the structural reference. That difference is retained as a limitation and has not been silently corrected.

## Use and reproduction

```powershell
uv sync --locked --all-groups
uv run --locked python -m bioforge.limonene restore-sources
uv run --locked python -m bioforge.limonene build --output results/m3_route_v1/reproduction_005
uv run --locked python -m bioforge.limonene simulate --growth-fraction 0.5 --parsimonious
uv run --locked python -m bioforge.limonene simulate --disable-mep --enzyme-cap BF_HMGS=1
uv run --locked python -m pytest -q
```

The model loader returns a fresh extension. Scenario changes are isolated by COBRA contexts. Builds publish all artifacts through a staging directory and refuse to overwrite an existing result directory. The exported model's default objective is limonene secretion with no imposed growth-retention floor. The scenario interface supplies a growth floor explicitly. Exported models include all inherited parent-model quality limitations.

## Completion boundary and next work

The engineered-route implementation and its conditional production feasibility assessment are complete. M3.1 still needs study-specific medium/activity alignment, and the complete engineered strain remains unresolved. M3.2 now has a production envelope and route FVA, with study-matched constraints still pending. M3.3 requires a defensible flux-to-assay comparison or a documented assessment of what the available measurements can support. M3.4 needs evidence-based parameterization and curation beyond the hypothetical sensitivities already executed.

The next concrete scientific task is to audit condition-matched uptake, biomass-time and enzyme-expression evidence and define defensible uncertainty ranges. The current rate model supplies a reproducible baseline for that audit. The M4 scored cohort and models retain their prior access history. New hybrid tuning must account for that final-set access and needs a new evaluation plan.
