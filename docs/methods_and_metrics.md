# Methods and metric registry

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
