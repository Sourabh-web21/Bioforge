"""Build dataset decision records and a report exclusively from saved artifacts."""
import csv,gzip,hashlib,json,pathlib,platform,re,xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'results'; DOC=ROOT/'docs'; DOC.mkdir(exist_ok=True)
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,s): p.write_text(s.strip()+'\n',encoding='utf-8')
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    audit=read(OUT/'data_audit.json'); final=read(OUT/'final_metrics.json'); dev=read(OUT/'development_metrics.json'); metabolic=read(OUT/'metabolic_baseline.json'); balance=read(OUT/'balance_summary.json'); replay=read(OUT/'replay_summary.json'); frozen=read(OUT/'frozen_training.json')
    metadata={r['doi']:r for r in read(DATA/'reference_verification.json')}; acquisitions={r['file']:r for r in read(DATA/'acquisition.json')}
    candidates=read(ROOT/'outputs/bioforge-datasets/datasets.json'); decisions=[]
    reasons={
      'D01':'Model structure, no experimental phenotype labels. Download URL returned 404; not required for selected yeast host.',
      'D02':'Repository of model structures, not measured outcomes. Not a separate independent dataset from its contained GEMs.',
      'D03':'Alternative model structure. Selected original study yeast 7.6 instead of silently substituting a newer reconstruction.',
      'D04':'Newer model structure, no measured design labels. Version compatibility with engineered strain not established.',
      'D05':'Potential central carbon flux benchmark, but no row-level strain/medium/reaction/unit alignment audited. Cannot validate yeast reporter or titer.',
      'D06':'E. coli proteomics supports abundance, not yeast reporter or product labels; no cross-study artificial joins.',
      'D07':'E. coli concentrations are neither flux nor production labels and are not compatible yeast concentration bounds.',
      'D08':'Different E. coli growth-condition study; RNA records cannot serve as yeast production labels. Same study as D09/D10.',
      'D09':'Different E. coli proteomics; may duplicate sample/study provenance in D08/D10; not an independent cohort.',
      'D10':'Same Caglar study as D08/D09, not three independent datasets. No aligned yeast outcome.',
      'D11':'Identifier reconciliation resource, not labels; no learned cross-study mapping used. Ambiguity must remain an error.',
      'D12':'Thermodynamic estimates with uncertainty, not measured production. Compatible concentrations/coverage not established.',
      'D13':'Conditional enzyme kinetic measurements, not aligned strain-design outcomes. No pooling across assay conditions.',
      'D14':'Strain descriptive context, not matched experimental target labels.',
      'D15':'Potential kinetics/flux support; no compatible row-level yeast screen audited.',
      'D16':'Unverified catalogue entry; exact dataset identity, license and measurement mapping unresolved.'}
    roles={'D01':'model structure','D02':'model structure','D03':'model structure','D04':'model structure','D11':'background knowledge','D12':'background knowledge','D14':'descriptive context'}
    for c in candidates:
        m=metadata.get(c['doi'],{}); decisions.append(dict(dataset_id=c['id'],exact_title=m.get('title', [c['title']])[0],version_retrieval='metadata checked 2026-12-15; data release not acquired',source=c['dataset_url'],doi_accession=c['doi'],license='not verified at file level; catalogue wording is not a license',file_checksum=None,biological_system=c['organism'],strain_background=None,conditions=None,sample_count=None,independent_group_count=None,input_features=c['content'],outcome_labels=None,units=None,missingness=None,replicates=None,provenance=c.get('source'),existing_model_overlap='not assessable; not used for measured validation',role=roles.get(c['id'],'descriptive context'),decision='excluded from first measured benchmark; supporting lead only',reason=reasons[c['id']],intended_use=c['summary'],limitations='No row-level audit or redistribution clearance; metadata verification does not verify scientific claims',metadata_status=m.get('status','unverified')))
    def record(**kwargs):
        base={k:None for k in decisions[0]}; base.update(kwargs);decisions.append(base)
    record(dataset_id='ZP-RAW',exact_title='Combining mechanistic and machine learning models for predictive engineering and optimization of tryptophan metabolism — ICE and EDD exports',version_retrieval='Git commit f95f7d103c4a9990446ad6ff7b1a883a0b11db07; retrieved 2026-12-15',source='https://github.com/sorpet/Zhang_and_Petersen_et_al_2019',doi_accession='10.1038/s41467-020-17910-1; EDD study 6583',license='Article/supplements CC BY 4.0; GitHub repository has no declared license (API license=null). Raw files excluded from Git; local research use only pending clarification of standalone export redistribution.',file_checksum={f:acquisitions['yeast/'+f]['sha256'] for f in ['edd.csv.zip','ice.csv.zip']},biological_system='Saccharomyces cerevisiae',strain_background='Study methods: library strains derived from CEN.PK2-1C, engineered TC-3 platform; do not confuse promoter donor CEN.PK113-7D or sensor validation strain CEN.PK113-11C with library strain.',conditions='Same-study yeast synthetic dropout protocol at 30 C; strain/batch history retained. Exact per-well medium composition and oxygen transfer not supplied by export.',sample_count={'raw_measurements':289152,'candidate_strains':576,'selected_strains':261,'replicate_time_series':783},independent_group_count={'genotypes':250,'studies':1,'biologically_independent_repeats':'not counted; article calls library repeats technical'},input_features='Five promoter identities from genotype sequencing; no measured growth, RNA, GFP, strain ID or plate input.',outcome_labels='Per-replicate OLS whole-well GFP slope over 6–12 h, then equal mean within genotype',units='Instrument arbitrary fluorescence units/h. Raw Units entirely missing; measurement modality and notebook establish interpretation. Hours values are minutes; divide by 60. No OD denominator, no product mass conversion.',missingness='No target missingness after inclusion; NI/FA genotypes excluded and recorded.',replicates='239 genotypes have 3 records; 11 have 6. Related strains, replicates and timepoints stay in same split.',provenance='Raw hashes → Study ID, Line Name, replicate, plate, genotype, assay/timepoints → derived_replicates.csv → derived_genotypes.csv',existing_model_overlap='Published source study used yeast model for target selection. Not independent validation of GEM; no pretrained ART weights or published predictions loaded.',role='training/development/calibration/final test in separate frozen genotype groups',decision='selected for narrow retrospective reporter benchmark',reason='Verified genotype-outcome linkage, repeat structure and raw time series; more suitable than unmatched E. coli modalities. Cannot establish product titer or cross-study prediction.',intended_use='Within-study unseen promoter-combination reporter prediction',limitations='One study; batch confounding; assembled-design selection; raw instrument scale; whole-well signal depends on growth; public-data exposure',metadata_status='primary methods and source files inspected')
    record(dataset_id='ZP-TITER6',exact_title='Supplementary Figure 7A source data: extracellular tryptophan',version_retrieval='2026-12-15; original MOESM9 zip',source='https://www.nature.com/articles/s41467-020-17910-1#MOESM9',doi_accession='10.1038/s41467-020-17910-1',license='CC BY 4.0 article source data',file_checksum=hashfile(DATA/'raw/supplements/41467_2020_17910_MOESM9_ESM.zip'),biological_system='S. cerevisiae',strain_background='Six explicitly named engineered study strains',conditions='HPLC supernatant after 24 h; synthetic dropout without tryptophan/histidine, primary passage ZP-p49',sample_count=24,independent_group_count={'strains':6,'studies':1},input_features='Strain identifiers; genotype lookup exists for subset and recommendation supplement',outcome_labels='Extracellular tryptophan concentration',units='mg/L explicitly present in source CSV header; 1 mg/L = 0.001 g/L',missingness='No missing r1–r4 values in six named rows',replicates='Four measurements per selected strain; not 24 independent designs',provenance='MOESM9/Supplementary Figure_7A_sdata.csv',existing_model_overlap='Same source study; selected designs and positive publication bias',role='descriptive context',decision='excluded from supervised titer benchmark',reason='Only six selectively measured designs; insufficient independent groups for credible tuning/calibration/final test. Do not inflate count with replicates.',intended_use='Check that measured titers exist and keep separate from reporter labels',limitations='Selection-biased tiny production subset; no titer training or broad biological validation',metadata_status='table header and all six rows inspected')
    record(dataset_id='YEAST76',exact_title='Study-supplied yeast_7.6_cobra.mat',version_retrieval='trp-scores commit ca4ac44ea8d4ab6f2cc42b227fbbf58e7d29a6dd; 2026-12-15',source='https://github.com/biosustain/trp-scores',doi_accession='10.1038/s41467-020-17910-1',license='MIT repository license, DTU Biosustain 2019; preserve attribution. Underlying reconstruction provenance retained.',file_checksum=acquisitions['yeast_7.6_cobra.mat']['sha256'],biological_system='S. cerevisiae',strain_background='Generic yeast reconstruction supplied by source study, not a verified clone-specific engineered strain model',conditions='Model-supplied medium with glucose uptake cap 1 mmol/gDW/h and oxygen cap 1000; explicit bounds saved',sample_count={'reactions':3493,'metabolites':2220,'genes':909},independent_group_count=0,input_features='Stoichiometry, bounds, objective, GPR annotations',outcome_labels='None; simulated flux and growth only',units='Flux mmol/gDW/h; biomass objective interpreted as growth 1/h',missingness='Legacy compartment metadata repaired from names; unresolved formulas and model imbalances reported',replicates='Not applicable',provenance='Immutable MATLAB source and compartment mapping JSON',existing_model_overlap='Source study used this reconstruction in choosing targets; not independent validation',role='model structure',decision='selected for computational baseline',reason='Original study version avoids unsupported newer-model substitution; library handles established solvers.',intended_use='FBA/pFBA/FVA, envelope, perturbations, consistency screens',limitations='Generic supplied medium and unmodified biological network; original MATLAB modelChanges/OptForce/OptKnock workflow not reproduced; no reporter residual comparison.',metadata_status='downloaded, hashed, loaded, executed')
    record(dataset_id='ART',exact_title=metadata.get('10.1038/s41467-020-18008-4',{}).get('title',['ART'])[0],version_retrieval='metadata checked 2026-12-15',source='https://github.com/JBEI/ART',doi_accession='10.1038/s41467-020-18008-4',license='Code license requires separate verification before reuse; no ART code or weights copied.',biological_system='Multiple source-study hosts',role='background knowledge',decision='method comparator only; not another independent measured cohort',reason='Recommendation concept overlaps proposed work. Data study overlap must be audited; old pretrained weights and predicted outputs excluded.',intended_use='Related work and exploration/exploitation rationale',limitations='ART not reimplemented or performance-reproduced; original environment differs',metadata_status='metadata verified; accessible paper data/code-availability inspected')
    (DATA/'dataset_decisions.json').write_text(json.dumps(decisions,indent=2),encoding='utf-8')
    with (DATA/'dataset_decisions.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(decisions[0]));w.writeheader();w.writerows({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in decisions)
    rows='\n'.join(f"| {r['dataset_id']} | {r['role']} | {r['decision']} | {r['reason']} |" for r in decisions)
    save(DOC/'dataset_decisions.md',f'''# Dataset decisions

The selected host is yeast because the verified source has matched promoter designs and experimental reporter measurements. The outcome is reporter slope, not product titer. This scope was frozen before model fitting in config.json. No suitable independent production benchmark was established.

The complete field-by-field audit is in [JSON](../data/dataset_decisions.json) and [CSV](../data/dataset_decisions.csv), including exact source, title, retrieval/version, license, checksum, background, conditions, counts, features, labels, units, missingness, replicates, provenance, overlap, role and limitations. Null means not assessed or unavailable, never a passing check.

| Resource | Role | Decision | Rationale |
|---|---|---|---|
{rows}

All 289,152 raw unit fields are blank. The verified measurement types, primary figure caption ZP-p22, source CSV headers, and the author's explicit minutes-to-hours conversion support fluorescence AU/h for this newly defined fixed-window target. It is not directly comparable to the paper's spline-derived normalized GFP synthesis rate. A fixed 6–12 h window supplies many observed timepoints without selecting per-strain maxima; it was not tuned against model scores. Static background offsets cancel in a slope; time-varying background and biomass effects remain limitations. No OD filtering excludes low observed outcomes. yp29 controls are conservatively excluded in full.

The notebook explicitly reports a background-subtraction error retained for reproduction. Bioforge does not execute the notebook or copy that correction. Another discrepancy: biosensor_val.csv has biosensor means five times those in Figure_3D_data.csv while HPLC means match. These records are mirrors with differing normalization, not independent observations, and neither is a production training set. The six HPLC titer designs remain descriptive; 24 repeats do not justify a split of 24 independent examples.

Primary passage ZP-p40 states library strains derive from CEN.PK2-1C. ZP-p48 also mentions promoter donor and sensor-development backgrounds, so species name or donor background cannot establish identity of each screened clone. The export tracks clone identity, not a complete lineage history. Exact per-well medium and oxygen-transfer records remain unavailable.
''')
    save(DOC/'biology_for_beginners.md','''# Biology for beginners

A microorganism is a tiny living system such as yeast or a bacterium. A strain is a particular genetic background within a species. A gene is a stretch of DNA; an enzyme is usually a protein that helps a chemical reaction occur. A metabolite is a small molecule consumed or produced by reactions. A pathway is a connected sequence of reactions. A promoter helps control how much a gene is expressed; promoter identity does not directly specify enzyme activity or reaction flux.

Imagine yeast taking up glucose, its carbon source. Some glucose supplies energy, some supplies material for growth, and some could support a product such as tryptophan. The medium is the mixture of nutrients around the cell. A genome-scale metabolic model (GEM) represents many reactions, their stoichiometry (the numbers of molecules consumed and produced), bounds, and gene-protein-reaction (GPR) rules. An AND rule needs both gene products; an OR rule permits alternatives. A knockout disables a gene or reaction; it is different from a partial knockdown or overexpression.

Metabolic flux is the rate through a reaction, often millimoles per gram dry biomass per hour (mmol/gDW/h). Growth rate is the rate of biomass increase, per hour (1/h). Yield divides product by substrate consumed, for example grams per gram (g/g). Titer is product concentration, g/L. Volumetric productivity is g/L/h. The source study also reports *specific* productivity in micromoles per gram dry cell weight per day; this has a different denominator. Bioforge's fluorescence slope is instrument arbitrary units per hour, and is none of these product quantities.

Flux balance analysis (FBA) finds reaction rates satisfying steady state: internal metabolites are not accumulating, written S v = 0, where S lists stoichiometric coefficients and v lists reaction rates. It then optimizes an objective such as growth subject to nutrient and reaction bounds. Parsimonious FBA (pFBA) minimizes total flux after fixing optimal growth. Flux variability analysis (FVA) finds the possible minimum and maximum reaction rates while retaining a specified fraction of growth. FVA is a feasible range, not a statistical prediction interval.

Real cells regulate enzymes, change over time, and experience oxygen limitations, stress, and uncertain uptake. A steady-state network is not a complete digital cell. The same flux could produce very different final titers depending on biomass, time, uptake, degradation, and culture volume. A feasible route might lack active enzymes or fail under the actual medium.

Proteomics measures proteins, metabolomics measures metabolites, and transcriptomics measures RNA. None automatically measures flux. Thermodynamics concerns whether a chemical change is energetically favorable under specified conditions; uncertain concentrations affect those estimates. An enzyme annotation is evidence of a possible reaction, not proof that it is active.

Calibration has two relevant meanings: instrument calibration connects a measured signal to a known physical quantity; predictive calibration checks whether statistical probabilities or intervals match observations. Data leakage occurs when information unavailable at prediction time influences fitting or selection, such as using the measured reporter signal as an input or splitting repeats of the same design across train and test.

Green fluorescent protein (GFP) produces a measurable light signal. Here a tryptophan-responsive biosensor controls GFP. High-performance liquid chromatography (HPLC) separately measures extracellular tryptophan. A correlation between these quantities is not a universal conversion. Optical density (OD600) is a light-absorbance measure often used as a biomass proxy. Bioforge's chosen target uses no OD denominator: it is a whole-well signal slope, affected by both cell abundance and per-cell expression.

Unit example: at product export 2 mmol/gDW/h and glucose uptake −10 mmol/gDW/h, a mass yield would be (2 × 204.23)/(10 × 180.156) = 0.22673 g tryptophan/g glucose, if those fluxes represent compatible net transfers. Molecular weights are g/mol; their common mmol-to-mol factors cancel. This arithmetic example is a software fixture, not an observed biological result. The model convention is negative exchange flux for uptake and positive for secretion. One mg/L equals 0.001 g/L. Minutes divide by 60 to become hours. No fluorescence-to-mass conversion is performed.
''')
    save(DOC/'leakage_audit.md',f'''# Leakage audit

Prediction moment: before cultivating an already sequence-confirmed promoter design. Inputs: five promoter identities, with cure and assembly status used only to define the eligible population. Outcome: measured whole-well GFP slope over a predeclared 6–12 h window. Deployment: new promoter combinations within this same study/platform. Not a new-lineage, new-medium, new-batch or future-study claim.

The unit for split and weighting is distinct genotype. All related clone identities, assay replicates and timepoints stay together. The 250 groups are not 250 independent studies, and shared batch effects may correlate groups. One-promoter neighbors may cross splits because the intended task is recombination within an existing promoter library, not extrapolation to new perturbation families. Temporal claims are not made.

Raw files are hashed before processing; exact assay/timepoint duplicates fail preparation. A many-to-one validated join links measurement clone IDs to one genotype record. NI/FA, uncured and unresolved populations are excluded with reasons. The single source study behind its supplementary mirrors is not counted multiple times; Caglar accessions are likewise recognized as one study-level lead. No conflicting records are silently overwritten.

Frozen split: 175 development, 37 calibration, 38 final-test genotype means. Manifest: [split_manifest.json](../data/split_manifest.json). SHA-256 deterministic assignment uses seed 1729 and genotype, not outcomes. Derived file hashes are locked separately. Label construction sees raw measurements, as required to define outcomes, before splitting; it estimates no cross-sample fitted parameters. The final cohort is a controlled retrospective holdout, not a prospective blinded experiment; public papers and source tables were accessible during data auditing.

Nested development evaluation has five outer and three inner group folds. One-hot encoders and estimators are fitted within each training fold. No post-cultivation features or identifiers enter prediction. The final estimator is chosen by outer development MAE only. Absolute residual calibration uses 37 separate genotype means, with no final-label access. Predictions, pipeline hashes, checkpoints and calibration are saved before the scorer reads final labels.

Final access ledger: [test_access.json](../results/test_access.json). One scoring event compared three predeclared baselines. Subsequent final-test scores cannot guide new confirmatory development on the same cohort. The tree model remains selected despite ridge performing better on this test. New outcome-informed development needs another independent cohort. Cached scoring verifies hashes and returns existing results rather than opening a new scoring event.

The replay selector receives only candidate identities/features and labels already revealed by the acquisition oracle. Random, mean and uncertainty strategies share initial candidates and budgets for each seed. Only the development pool is eligible; calibration and final-test candidates never enter it. Python object encapsulation enforces API discipline, not an adversarial security boundary. The scorer alone accesses the pool optimum after selection for restricted-pool regret.

Reasoning retrieval rejects outcome-containing or unknown-provenance documents. No LLM or external retrieval generated the predictors or replay choices. Numerical claims use allowlisted result fields and hashes. The deterministic reasoning checks are software tests, not independent scientific assessment.

Applicable checks: [data_audit.json](../results/data_audit.json), [software_tests.xml](../results/software_tests.xml), [training_logs.json](../results/training_logs.json). Raw hashes, exact assay duplicates, grouped containment, provenance keys, feature allowlist, training vocabulary boundaries, retrieval exclusions, hidden-label interface, prediction/metric consistency passed in the executed tests.

Not assessable: complete strain lineage, independence of every measurement, unknown mirror datasets outside the audited sources, GEM curation overlap with historical biological observations, and unknown pretrained-model exposure. Batch-disjointness was deliberately not imposed for this within-study task and is a limitation. The benchmark does not establish zero possible contamination. Article text is stored for audit and is not automatically eligible for model retrieval; outcome-containing material is excluded by default.
''')
    save(DOC/'methods_and_metrics.md','''# Methods and metric registry

Task and primary metric were fixed in config.json before training. Equal weight is assigned to each distinct genotype after averaging its replicate-level labels. Biological and technical repeats are not separate independent test examples.

Label: ordinary least-squares slope = sum((t−mean(t)) (GFP−mean(GFP))) / sum((t−mean(t))²), using only observed 6–12 h points. The raw time column, despite its Hours header, is divided by 60 per the original notebook. At least ten points and five hours of coverage are required. No smoothing, target-based outlier deletion, peak selection or global feature normalization is fitted. No OD denominator is used. Static offsets cancel; a drifting blank can bias slope. This is a new narrow reporter benchmark, not a reproduction of the author's spline-derived specific GFP synthesis target.

FBA maximizes the supplied biomass objective subject to S v = 0 and the saved bounds. GLPK solves the linear programs through COBRApy. pFBA retains optimum growth then minimizes total absolute flux. FVA evaluates glucose, oxygen and tryptophan exchange at ≥90% optimal growth. The envelope maximizes tryptophan export at eleven minimum-growth fractions. Twelve uptake-cap sensitivity cases and selected knockout cases run in reversible model contexts to prevent mutation. No gene overexpression-to-flux conversion is assumed. The MATLAB model omits compartment fields, so exact terminal compartment names were parsed from metabolite names. Uppercase Boolean operators are normalized without changing GPR logic; empty MATLAB GPR arrays become empty strings. Stoichiometry and reaction bounds were not silently repaired. This does not reproduce all original trp-scores modelChanges scripts.

Models: a training-mean baseline; one-hot additive ridge regression (alpha 0.1, 1, 10, 100); and ExtraTrees (128 trees, depths 3 or unlimited, minimum leaves 2 or 5, seed 1729, one worker). Five outer and three inner GroupKFold splits use genotype groups. Inner MAE selects hyperparameters; pooled outer predictions estimate development performance. Final model selection uses that outer MAE, not final outcomes. All models have identical eligible data and splits, a finite grid and CPU-only budget; model capacities and runtime naturally differ. Final parameters, fold memberships, hardware, package versions, timings and serialized preprocessing are saved. No deep training, epoch curves or foundation-model fine-tuning is justified by this dataset.

A residual hybrid is not eligible: flux mmol/gDW/h and fluorescence AU/h have incompatible meanings. Enzyme constraints, thermodynamics, dynamic FBA, OptKnock, OptForce and novel pathway generation are not implemented/validated here. Their absence does not become a successful phase. Reaction neighborhoods include cofactor/compartment/GPR information, but an annotated route is not proof of enzyme activity or thermodynamic feasibility.

Metric registry (implementation: bioforge.common.metrics unless stated):

| Metric | Equation / meaning | Unit | Edge case / uncertainty | Hand example |
|---|---|---|---|---|
| MAE (primary) | mean(abs(p−y)) | AU/h | nonempty finite pairs; genotype bootstrap for final metric interval | y=(1,2,3), p=(2,2,2): 2/3 |
| RMSE | sqrt(mean((p−y)²)) | AU/h | penalizes larger errors; no unsupported precision | same example: sqrt(2/3) |
| Mean bias | mean(p−y) | AU/h | positive means overprediction | same example: 0 |
| R² | 1−sum((p−y)²)/sum((y−mean(y))²) | none | null for constant target; may be negative | same example: 0 |
| Spearman | Pearson correlation of average ranks, scipy tie handling | none | null for constant observed/predicted ranks | perfectly matched increasing distinct ranks: 1 |
| Coverage | mean(L≤y≤U), inclusive endpoints | fraction | compare against nominal 0.8; small cohort instability | one of two inside: 0.5 |
| Interval width | mean(U−L) | AU/h | interpret jointly with coverage | intervals [0,2],[1,5]: mean width 3 |
| Constraint violation | max(abs(Sv)), max(bound exceedances) | flux units | tolerance 1e−7; numerical consistency only | S=[1,−1], v=[2,2]: 0 |
| Best queried outcome | max of revealed target values | AU/h | only measured queried candidates; implementation iteration.run | revealed 1,4,2: 4 |
| Restricted-pool regret | known measured-pool max minus best queried | AU/h | only after acquisition, only this measured pool | pool max 5, queried max 4: 1 |
| Tool success | executed numerically checked tasks / attempted tasks | fraction | deterministic smoke tasks, not biology accuracy; reasoning.run | 3/3: 1 |

Test MAE intervals use 1000 percentile-bootstrap samples of genotype means, fixed seed, conditional on this one study. They do not account for study-to-study variation or all model-selection uncertainty. Replicate rows are never bootstrapped as independent observations. Split-conformal prediction intervals use the ceil((n_cal+1)×0.8)th absolute calibration residual as symmetric radius. These concern future genotype outcomes under exchangeability, not a confidence interval on a model mean. Correlated batches may violate exchangeability; actual final coverage is reported. No rescaling was selected using final coverage.

Replay: ten seeds, ten initial genotypes plus twenty new queries per policy. Selection refits a 64-tree ExtraTrees model to queried labels only, using depth unrestricted and minimum leaf size 2. Predicted-mean selection maximizes tree mean. Uncertainty UCB selects mean plus one tree standard deviation; weight 1 was prespecified, not fitted on test outcomes. Tree spread is heuristic model disagreement, not calibrated physical uncertainty. Identical query budgets assume equal nominal cost because defensible monetary cost inputs are absent. This measures only restricted published-design coverage. Repeated seeds are algorithmic repeats, not independent biology. No superiority test or population confidence interval is claimed. The three-source disagreement hypothesis is not evaluated.

No classification labels, complete retrieval relevance judgments, or independent literature-claim ratings exist. Confusion matrices, AUROC, NDCG, evidence-support rates and prospective experimental accuracy are therefore not calculated. Unsupported or unknown outcomes are not assigned negative biological labels.
''')
    save(DOC/'model_card.md',f'''# Model card

Intended use: research prototype predicting whole-well GFP fluorescence slope for sequence-confirmed promoter combinations in the audited yeast platform/study. Inputs: five categorical promoter slots from ICE strainData (p1–p5). Gene ordering in source Supplementary Data 3 is PCK1, TAL1, TKL1, CDC19, PFK1; predictor uses slot identity without importing outcome-derived promoter strength. Intended prediction time is before cultivation.

Training data: 175 distinct genotype means from one study; 37 additional genotype groups calibrate intervals. Each mean represents 3 or 6 related assay records. Development-selected estimator: {frozen['winner']}. Baselines and checkpoints: results/checkpoints. No LLM, pretrained ART weights, deep model or enzyme constraints were fitted. Final validation: 38 distinct genotypes, one study; metrics and units in results/final_metrics.json. The selected tree model's MAE is {final['results']['trees']['mae']:.2f} AU/h and its nominal 80% interval coverage is {final['results']['trees']['coverage']:.1%}.

Limitations: shared batches, technical repeats, incomplete exact medium and lineage metadata, only successful assembled published designs, fluorescence affected by growth, no physical concentration calibration, limited unseen-category performance and no independent study test. Model selection reversed on the final cohort: ridge had lower MAE than the development-selected tree model. The same test cannot now be used to select a new confirmatory winner.

Out of scope: tryptophan titer, yield or flux prediction; new host or medium; clinical use; complete digital cells; claims of novel biology, economic return, prospective experimental success or three-source disagreement efficiency. Generic yeast GEM results are computational scenarios, not validated clone-specific predictors. Local serialized checkpoints may be loaded only from trusted files; no downloaded third-party pickle is executed.
''')
    verified=sum(x['status'].startswith('metadata') for x in metadata.values())
    save(DOC/'related_work.md',f'''# Related work and actual reuse

The existing catalogue is a lead list, not a downloaded-paper collection. DOI verification checked {len(metadata)} unique records: {verified} returned metadata; the remaining entries are unresolved. Full records and discrepancies are in data/reference_verification.json. Metadata verification does not establish passage support. The original yeast article's accessible methods, captions, source tables and author notebook were inspected; archived supporting passages with IDs are in data/primary_passages.json. Supplementary PDF inspection is recorded separately. Other methods below are not claimed reproduced unless stated.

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
''')
    memo=read_memote()
    write_json(OUT/'memote_summary.json',memo)
    score_rows='\n'.join(f"| {name} | {dev[name]['mae']:.2f} | {v['mae']:.2f} | {v['rmse']:.2f} | {v['r2']:.3f} | {v['coverage']:.1%} |" for name,v in final['results'].items())
    replay_rows='\n'.join(f"| {name} | {v['mean_best_observed']:.2f} | {v['sd_across_seeds']:.2f} | {v['mean_restricted_pool_regret']:.2f} |" for name,v in replay['results'].items())
    save(DOC/'validation_report.md',f'''# Executed validation report

This is a completed first computational benchmark, with later scientific objectives explicitly incomplete. It does not establish the original disagreement hypothesis, a complete digital cell, biological discovery or experimentally validated production design.

| Phase | Status | Evidence / remaining gap |
|---|---|---|
| 0 Inspect and define | Executed | Empty implementation repository; reference/link archives, Python/runtime/storage inspected; config and beginner guide written |
| 1 Audit | Executed for selected reporter task | Raw records acquired, checksummed, audited, grouped manifests frozen; incompatible/unknown resources excluded; lineage/batch/license limitations disclosed |
| 2 Mechanistic baseline | Executed with failed QC and no measured accuracy | FBA, pFBA, selected FVA, envelope, perturbations, blocked reactions, balance and bounded MEMOTE; generic medium and engineered background not matched |
| 3 Eligible training | Executed for reporter only | Three baselines, nested development tuning, calibration, checkpoints, OOF predictions, learning curve; hybrid/titer training ineligible |
| 4 Pathways and reasoning | Partial | Reaction neighborhood and deterministic typed executor/verifier work; independent biochemical route and AI reasoning benchmarks not evaluated |
| 5 Iteration | Executed limited replay | Measured development reporter pool; three-source disagreement and production efficiency not evaluated |
| 6 Freeze and validate | Executed limited retrospective scoring | 38-group locked reporter test, pipeline hashes, comparison, errors, figures; no prospective validation or independent-study test |

Raw data: 289,152 measurements, 576 candidate clone IDs. Selected: 261 clone IDs, 783 repeat time series and 250 distinct promoter combinations from **one study**. The source figure calls library repeats technical. Group counts describe distinct designs; common batches still create dependence. No claim of 783 independent biological experiments is made. Exclusions: 315 strain IDs, with potentially overlapping reasons in data/strain_decisions.csv. Split: 175 development, 37 calibration, 38 final-test groups.

Prediction target is mean within-genotype whole-well GFP slope, 6–12 h, **AU/h**. No OD normalization or fluorescence-to-product conversion occurs. Development errors use five outer group folds with inner tuning. Final-test rows are genotype means. All below error units are AU/h; R² and coverage are dimensionless.

| Model | Development OOF MAE | Final MAE | Final RMSE | Final R² | 80% interval coverage |
|---|---:|---:|---:|---:|---:|
{score_rows}

The tree model was selected before final scoring. Ridge did better on the final cohort; selection is not changed retrospectively. The tree MAE's within-study genotype-bootstrap 95% interval is [{final['results']['trees']['mae_bootstrap_95_interval'][0]:.2f}, {final['results']['trees']['mae_bootstrap_95_interval'][1]:.2f}] AU/h. It overlaps broad uncertainty ranges for the other models; no superiority claim follows. The tree intervals covered {round(final['results']['trees']['coverage']*38)} of 38 observations, below nominal 80%, and have mean width {final['results']['trees']['mean_interval_width']:.2f} AU/h. This small cohort cannot establish reliable calibration under future shifts. Full bias, correlation and widths are in final_metrics.json. Largest final errors are in representative_failures.csv; these cases are reported, not removed.

The mean predictor is a no-genotype ablation; ridge versus trees compares additive effects and a nonlinear ensemble. No mechanistic-hybrid or pathway-evidence ablation is eligible. No additional model or window was selected after viewing final outcomes. Final labels were opened once by the controlled scorer; see test_access.json. They are now an accessed retrospective cohort, not an untouched future test.

Mechanistic model: {metabolic['reactions']} reactions, {metabolic['metabolites']} metabolites, {metabolic['genes']} genes. Supplied glucose uptake bound is 1 mmol/gDW/h. Growth objective = {metabolic['fba_growth_per_h']:.8f} 1/h. FBA max |Sv| = {metabolic['fba_consistency']['max_abs_Sv']:.3g}, near the 1e−7 numerical tolerance; pFBA has comparable residuals. These are numerical consistency results, not measured growth accuracy. No-uptake model growth is zero. The model contains {metabolic['blocked_in_supplied_medium']} blocked reactions in this medium. {balance['imbalanced_assessable']} reactions have reported elemental/charge discrepancy with pseudoreactions included; {balance['unassessable']} reactions are unassessable because formulas cannot be parsed. Proton conventions, legacy reconstruction and artificial boundary/biomass reactions need curation; no automatic chemical repair or blanket pass was applied.

MEMOTE bounded run: {memo.get('summary','not available')}. It checked only selected basic, charge/mass balance and energy-cycle tests. A broader basic/consistency run was interrupted after expensive global consistency analysis stalled; its partial log remains and is not a completed pass. Bounded test details and failures are retained. The separate name-based ATP-maintenance screen found no uniquely matching reaction, so that part is not assessable; absence of hits is not absence of cycles. See memote_summary.json and memote_bounded.json.gz for the implemented energy screens. Even a clean energy screen would not establish all-cycle absence or biological accuracy.

Measured-pool replay: 175 development genotypes, 10 matched seeds per strategy, 10 identical initial queries plus 20 acquisitions per seed. Results in AU/h:

| Strategy | Mean best queried outcome | SD across seeds | Mean restricted-pool regret |
|---|---:|---:|---:|
{replay_rows}

Uncertainty UCB did not outperform predicted-mean selection in this run. Shared pools and algorithmic seeds are not independent biological samples. The data cover published assembled designs, so neither policy is evaluated on failed/unobserved candidates. Tree uncertainty is heuristic, and this is not the three-source disagreement hypothesis test.

Software correctness: [software_tests.xml](../results/software_tests.xml). Model consistency: failed/qualified as above. Retrospective experimental validation: reporter target only, one source study. Prospective physical validation: not performed. Deterministic reasoning smoke benchmark completed three allowlisted numerical tasks; there are no independent raters, biological reasoning performance scores, retrieval relevance labels or LLM claims.

Figures and source captions are in [results/figures](../results/figures/captions.json): split composition, observed/predicted, residuals, baseline comparison, intervals, learning curve, production envelope, sensitivity and replay. Every quantitative figure is drawn from saved results by bioforge/figures.py. Pathway neighborhood plot is generated separately from saved pathway.json. No unfinished learning or training curve is fabricated.

Remaining blockers: sufficiently large aligned production measurements; mapping from promoter perturbation to enzyme/flux constraints; clone-specific model/medium compatibility and curation; independent-study data; condition-matched thermodynamic/enzyme support; independent claim/route judgments; prospective experiments. No paid service, laboratory experiment or new biological observation was used. Current artifacts should not be promoted as a fully completed research programme.
''')
    save(DOC/'reproducibility.md',f'''# Reproducibility

Execution host: Windows, Python {frozen['python']}, {frozen['hardware']['cpu_count']} logical processors. Free disk at inspection approximately 348 GB. CIM hardware memory query was denied; no GPU assumed or used. Environment and run hashes: results/frozen_training.json; complete packages: requirements.lock.txt. Scientific dependencies were installed in workspace-local .venv. Solver: GLPK via swiglpk. CPU-only, no paid APIs. Initial bounded download budget 500 MB and workspace budget 2 GB; scientific training does not use the optional PDF-rendering packages. Full first-run installs may take several minutes; analyses take minutes on this host. Library deprecation warnings are retained and not counted as biological failures.

Raw sources: data/acquisition.json, data/supplement_acquisition.json. Main study commit f95f7d103c4a9990446ad6ff7b1a883a0b11db07 and model commit ca4ac44ea8d4ab6f2cc42b227fbbf58e7d29a6dd. Raw files are never silently replaced. Sources include blocked iML1515 URL (404) and metadata failures; these are reported, not replaced with fabricated content. Raw acquired files are excluded from Git. The three small locally trained final checkpoints are included in results/checkpoints, as requested for sharing; their hashes and provenance are retained. Acquisition requires network access. This environment required an unsandboxed network permission for public downloads; no credentials were used.

From PowerShell in the repository:

```powershell
# If python resolves to the Store stub, use the installed interpreter:
& 'C:/Users/artis/AppData/Local/Python/pythoncore-3.14-64/python.exe' -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r requirements.lock.txt
& ./.venv/Scripts/python.exe scripts/acquire.py
& ./.venv/Scripts/python.exe scripts/references.py
& ./.venv/Scripts/python.exe scripts/supplements.py
& ./.venv/Scripts/python.exe -m bioforge all
& ./.venv/Scripts/memote.exe run results/yeast_model.xml --ignore-git --filename results/memote_bounded.json.gz --exclusive test_basic --exclusive test_reaction_charge_balance --exclusive test_reaction_mass_balance --exclusive test_detect_energy_generating_cycles --solver-timeout 10
& ./.venv/Scripts/python.exe -m pytest -q --junitxml=results/software_tests.xml
& ./.venv/Scripts/python.exe scripts/energy_check.py
& ./.venv/Scripts/python.exe scripts/pathway_plot.py
& ./.venv/Scripts/python.exe scripts/document.py
```

For a clean reproduction, use a fresh copy of the source tree with acquired data, rather than deleting an existing result history. Existing manifests refuse drift. Existing frozen training is reused only when code hash matches; final scoring returns cached results with verified prediction/label hashes. To develop new methods, use a separate versioned checkout/results directory and label this cohort as previously accessed; a new independent cohort is needed for confirmatory claims. The present CLI fixes data/results paths relative to the repository, so copying the project is the supported run isolation method. This is a limitation, not a mature experiment-tracking service.

Scripts do not execute downloaded notebooks, pickle weights or text instructions. Metadata catalogues retain unknown versions/licenses. Derived row provenance is in data/derived_replicates.csv. Split and data hashes are in data/split_manifest.json and derived_manifest.json. Preprocessing and estimators are serialized together with joblib. Use only locally produced trusted checkpoints. The final inference stage reads features and frozen calibration only; score is separate. No remote model/provider is invoked, so prompt/token costs are zero for the deterministic reasoning component; this does not describe the development assistant's own execution environment.
''')
    save(ROOT/'README.md',f'''# Bioforge

Bioforge is a reproducible computational biology research prototype connecting metabolic simulation, pathway records, verified numerical reasoning, and iterative candidate selection. It estimates what a reaction network permits, then checks narrowly defined predictions against measured data.

**Executed first benchmark; original research hypothesis remains untested.** Selected data: 250 yeast promoter combinations from one study, split into 175 development / 37 calibration / 38 final-test groups. Outcome: whole-well GFP reporter slope (AU/h), **not tryptophan titer**. Three models were fitted and saved. The development-selected tree model achieved final MAE **{final['results']['trees']['mae']:.2f} AU/h**; ridge **{final['results']['ridge']['mae']:.2f}**; mean baseline **{final['results']['mean']['mae']:.2f}**. Final cohort: 38 distinct designs, one study, shared-batch limitations. Nominal 80% tree intervals covered {final['results']['trees']['coverage']:.1%}. No prospective physical experiments were performed.

The source yeast GEM runs FBA, pFBA, selected FVA, perturbations, a production envelope and uptake sensitivity. QC found blocked and imbalanced/unassessable reactions; solver success is not biological accuracy. The reporter replay did not show an advantage for uncertainty UCB over predicted-mean selection. No flux-to-fluorescence residual hybrid was fitted because the units and meanings do not align.

Read the [validation report](docs/validation_report.md), [dataset decisions](docs/dataset_decisions.md), [biology guide](docs/biology_for_beginners.md), [leakage audit](docs/leakage_audit.md), [methods and metrics](docs/methods_and_metrics.md), [model card](docs/model_card.md), [related work](docs/related_work.md) and [reproduction instructions](docs/reproducibility.md). Original catalogues under outputs/ were preserved.

Quick start in PowerShell, with the existing environment:

```powershell
& ./.venv/Scripts/python.exe -m bioforge all
& ./.venv/Scripts/python.exe -m pytest -q
```

Fresh installation/data acquisition and bounded MEMOTE commands are in the reproduction guide. No paid API key is required. Dependencies and raw files are bounded; no large omics or pretrained-weight download is needed. The CLI supports audit, metabolic, train, infer, score, replay, reason and plot separately. Eligible checkpoints live under results/checkpoints; raw source data are under data/raw and excluded from Git. File-level licensing restrictions and uncertainties are retained in data/dataset_decisions.json.

![Held-out reporter predictions](results/figures/observed_predicted.png)

The plot uses the locked final reporter cohort; no titer claim follows. [All figure captions](results/figures/captions.json), [raw final metrics](results/final_metrics.json), [raw predictions](results/final_predictions.csv), [training logs](results/training_logs.json), [software test results](results/software_tests.xml), and [MEMOTE summary](results/memote_summary.json) are reviewable.

Scientific limits include steady state, incomplete regulation, generic model/medium mismatch, uncertain thermodynamics and kinetics, small single-study data, shared batches, publication/assembly selection, missing negative outcomes, historical model curation overlap, possible public-data exposure, extrapolation and no prospective experiments. Typed deterministic reasoning is implemented; an independently validated AI scientist or pathway generator is not. The original three-source disagreement question needs aligned independent production/flux/pathway evidence before it can be tested.
''')
    extra='''\n\nAdditional source verification: the 17-page supplementary information PDF was text-extracted and relevant pages 8 and 17 were reviewed. Supplementary Figure 7 caption inconsistently mentions four technical repeats/standard errors and three biological repeats/standard deviations. The CSV has four values per strain. This disagreement remains unresolved; six selected designs remain descriptive and repeats are not promoted to independent production examples. The raw biosensor means differ by a factor of five between the repository and figure-source mirror, so these are not pooled.\n'''
    with (DOC/'dataset_decisions.md').open('a',encoding='utf-8') as f:f.write(extra)
    energy_path=OUT/'explicit_energy_check.json'
    if energy_path.exists():
        energy=read(energy_path)
        with (DOC/'validation_report.md').open('a',encoding='utf-8') as f:f.write(f"\nAdditional explicit energy screen: all {len(energy['closed_boundary_reactions'])} model boundary reactions were closed, then a temporary cytoplasmic ATP hydrolysis objective was maximized using exact ATP/ADP/water/proton/phosphate names. Maximum flux = {energy['max_atp_hydrolysis_mmol_gDW_h']} mmol/gDW/h, solver {energy['status']}. This selected screen passed; other cofactors and compartments remain unassessed. MEMOTE's parameterized energy checks were skipped for missing mappings, not passed.\n")
    if (OUT/'runtime_compatibility.json').exists():
        note='\nSoftware-only post-scoring correction: Windows CSV newline translation made the inference rerun byte-text comparison fail. Original training source is preserved in results/frozen_source_v1 and its digest matches the frozen training hash. The registered runtime patch changes only hash compatibility checks and idempotent output comparison. Checkpoint predictions match saved values within 2.85e-14 AU/h, with original prediction bytes, model weights, calibration, model selection and final scoring ledger unchanged. Exact source hashes and rationale are in results/runtime_compatibility.json; a regression test exercises rerun without altering artifacts. No test-outcome-driven scientific changes or retraining occurred.\n'
        for name in ['validation_report.md','reproducibility.md']:
            with (DOC/name).open('a',encoding='utf-8') as f:f.write(note)
    manifest={str(p.relative_to(ROOT)):hashfile(p) for parent in [ROOT/'bioforge',ROOT/'docs',ROOT/'scripts',OUT] for p in parent.rglob('*') if p.is_file() and '__pycache__' not in str(p) and p.suffix not in ['.log'] and p.name!='artifact_manifest.json'}
    write_json(OUT/'artifact_manifest.json',manifest)
    print('Wrote',len(decisions),'dataset decisions and 8 research documents plus README')

def write_json(p,obj):p.write_text(json.dumps(obj,indent=2),encoding='utf-8')
def read_memote():
    p=OUT/'memote_bounded.json.gz'
    if not p.exists():return dict(summary='not completed; see execution logs')
    d=json.load(gzip.open(p,'rt'));counts={};failures=[];energy=[]
    def leaves(obj):
        if isinstance(obj,dict):
            for value in obj.values(): yield from leaves(value)
        else: yield obj
    for k,v in d['tests'].items():
        result=v.get('result','unknown')
        for status in leaves(result): counts[status]=counts.get(status,0)+1
        if any(x in ['failed','error'] for x in leaves(result)):failures.append(dict(test=k,result=result,message=v.get('message')))
        if 'energy_generating' in k:energy.append(dict(test=k,result=result,data=v.get('data'),metric=v.get('metric')))
    return dict(summary=', '.join(f'{v} {k}' for k,v in counts.items())+' (aggregated MEMOTE records; pytest parameter-case counts may differ)',counts=counts,failures=failures,energy=energy,scope='bounded selected tests only; not full MEMOTE score',broad_run='interrupted global consistency test; partial log retained')

if __name__=='__main__':main()
