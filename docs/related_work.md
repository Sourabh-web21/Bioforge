# Related work and actual reuse

The existing catalogue is a lead list, not a downloaded-paper collection. DOI verification checked 55 unique records: 48 returned metadata; the remaining entries are unresolved. Full records and discrepancies are in data/reference_verification.json. Metadata verification does not establish passage support. The original yeast article's accessible methods, captions, source tables and author notebook were inspected; archived supporting passages with IDs are in data/primary_passages.json. Supplementary PDF inspection is recorded separately. Other methods below are not claimed reproduced unless stated.

| Reference | Role / overlap | Actual use and status |
|---|---|---|
| Orth et al., 10.1038/nbt.1614 | FBA assumptions | Background; numerical implementation delegated to COBRApy, not copied |
| COBRApy, 10.1186/1752-0509-7-74 | Simulation library | Installed API used for FBA, pFBA, FVA and perturbations; current official simulation documentation checked |
| iML1515, 10.1038/nbt.3956 | E. coli structure | Metadata verified; not chosen; no E. coli label validation |
| MEMOTE, 10.1038/s41587-020-0446-y | Model QC | Bounded basic, balance and energy checks run; failed checks retained; not an experimental-accuracy score |
| OptKnock, 10.1002/bit.10803 | Established intervention method | Not implemented; reaction/gene knockouts are not branded OptKnock |
| OptForce, 10.1371/journal.pcbi.1000744 | Intervention constraints | Not implemented; matched reference flux observations absent |
| RetroPath2.0, 10.1016/j.ymben.2017.12.002 | Route generation | Not implemented; local reaction neighborhood is not retrosynthesis |
| eQuilibrator, 10.1093/nar/gkab1106 | Thermodynamic estimates | Not integrated; concentration/condition compatibility not established |
| ART, 10.1038/s41467-020-18008-4 | ML recommendation and uncertainty | Major conceptual overlap; no ART code, weights or predicted labels loaded; heuristic tree replay is not ART reproduction |
| ChatGEM, github.com/pnnl/ChatGEM | Agentic GEM simulation | Comparator lead; metadata title checked, repository performance not reproduced |
| PathwaySeeker, github.com/pnnl/PathwaySeeker | Evidence-grounded pathway reasoning | Comparator lead; no independently labelled reasoning benchmark completed |
| MechAInistic, 10.64898/2026.05.11.723319 | Auditable reasoning | Preprint. Current Crossref title is “MechAInistic: A Reviewer-Supervised Multi-Agent LLM System for Auditable Mechanistic Drug-Hypothesis Generation”, different from the catalogue's earlier title. DOI/version is not evidence of method equivalence; version history and full current methods not verified |
| Leveraging large language models for metabolic engineering design, 10.1016/j.tibtech.2026.03.026 | Close hybrid-design overlap | Metadata verified; full primary methods and claims not independently passage-audited; no novelty claim |
| GECKO 3.0, 10.1038/s41596-023-00931-7 | Enzyme constraints | Not integrated; compatible enzyme abundance/activity unavailable |
| Zhang, Petersen et al., 10.1038/s41467-020-17910-1 | Same yeast design/learning problem | Original data/model sources used; raw export reprocessed using an explicitly different fixed-window target. Six titer designs too small/selected for claimed titer benchmark. Does not reproduce original performance figures |

The specific hypothesis is whether disagreement among mechanistic predictions, pathway evidence and measured outcomes improves investigation selection over predicted production alone. The present outputs do not test that hypothesis: no aligned independent flux-to-reporter or pathway-evidence labels exist. Existing recommendation and hybrid-design work substantially overlaps the project. A reproducible negative or modest baseline is a valid deliverable; uniqueness and state-of-the-art status are unestablished.

License/reuse: no author notebook or third-party pickle was executed. The MIT-licensed MATLAB model and original file are retained locally with its license; only compartment metadata and Boolean syntax are adapted. Existing catalogue artifacts are preserved. Third-party source data and model-derived exports are not represented as newly authored biology.
