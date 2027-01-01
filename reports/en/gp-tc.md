# GP‑Tc | Can a 2.93 K prediction rank a family of superconductors?

[简体中文](../zh/gp-tc.md) · **English** · [Interactive report](https://felixjiashengfu.github.io/aimi-materials-observatory/en/gp-tc.html) · [Overview](../../README.en.md)

> **Finding.** Applying the released four-channel regressor to the room-temperature refinement gives 2.9339 K for PtPb₃Bi. The fitted constant mean was already 2.9651 K. For three related Au, Pd and Rh compounds, the measured range is 1.50 K and the reconstructed range is 0.106 K. Discovering a productive structural motif and ranking members of that family require separate tests.

## 01 Establish the experimental chronology

[Lesser et al.](https://doi.org/10.1038/s41563-026-02819-9) published online on 16 December 2026. Figure 4 reports a classifier score of 0.756, a prediction of 2.93 K and a transition at 2.98 K by susceptibility and transport. The 0.05 K difference is a single absolute error. It estimates neither a test-set MAE nor how many attempts failed.

[Response 5 in the peer review file](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM2_ESM.pdf) describes how chemical substitution around that structure led to Au, Pd and Rh members. They were absent from the screened ICSD catalog. The [family study](https://doi.org/10.1021/acs.chemmater.6c01826) appeared online on 19 August 2026, before the GP‑Tc journal article. Publication dates can invert the chronology of discovery. The three compounds were motif-guided follow-ups, outside the original ranked list.

A different check concerns Nd₀.₈Sr₀.₂NiO₂, a nickelate family poorly represented in the training sources. The authors compare against a previously reported 9–15 K range, assuming uniform doping and a single phase. This retrospective comparison has a different evidential role from choosing PtPb₃Bi before measuring it.

## 02 How the training population was constructed

[3DSC](https://doi.org/10.1038/s41597-023-02721-y) matches SuperCon measurements to structures. Where no exact composition is available in ICSD, one can adjust occupancies in a parent structure while retaining its coordinates. This produces a structural proxy. Oxygen vacancies, relaxation and phase purity may differ within one empirical formula.

[Supplement I.A, Tables S1–S2](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf) starts with 76,037 featurized CIFs for 8,781 materials. To compare multiple CIFs for a composition, the authors used pairwise distances among 2,033 superconductors with one CIF each. They set a first-percentile threshold for each of 31 first- and second-order channels. The main text also uses a normalized-distance shorthand. Preserve the per-channel rules, threshold files and version when reproducing the filtering.

| Task | Population | Public loader split | Target |
|---|---|---|---|
| Regression | 4,325 nonzero transitions | 3,460 train / 865 test | Tc conditional on superconductivity |
| Classification | 5,735 rows, last two set aside, leaving 4,206 positive and 1,527 negative | 4,586 train / 1,147 test | Similarity to known superconducting examples |

Both loaders use seed 2 and test fraction 0.2. Classification uses the first 1,024 training inputs as inducing locations. Selection matters. Table S2 retains 944 positive cuprates and drops 1,173. The reported metrics describe the retained population.

## 03 Why electron-affinity differences matter

Atomic electron affinity describes the energy change when a gas-phase atom accepts an electron. A histogram of absolute affinity differences between neighbors preserves both similar contacts and chemically dissimilar contacts. Changing adjacency at fixed composition can alter their proportions. This local proxy cannot be interpreted directly as crystal charge transfer, pairing interaction or a superconducting gap.

The 67 histograms split into 10 site, 21 pair and 36 triplet channels. Site-level inversion, mirror, proper and improper rotation descriptors average to an 11-component vector. See the [feature map](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/FEATURE_INDEX_MAPPING.md) and [site extraction](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/SplitGraphletSymmetryProcessor.py#L194-L239). The [regression entry point](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/GP_Regression_pred.py#L34-L47) takes indices 13, 18, 26 and 30 for absolute affinity difference, mean atomic weight, mean periodic-table column and distance. It also receives all 11 symmetry features.

Figure 2 reports R² ≈ 0.93 for the full model and 0.922 after pruning to four features. Choosing four of 21 pair and 11 symmetry descriptors gives 35,960 combinations. Supplement V.A describes comparing deletions on test R². Future evaluation should select features in inner folds and access the outer set after freezing the model. The released four-histogram-plus-symmetry checkpoint represents a specific feature set.

## 04 From distributions to posterior predictions

Training counts define a weighted mean and SD for each channel's bin centers. The one-dimensional W₁ distance between normalized histograms equals the area between their CDFs. The [implemented kernel](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/sc_train_gp-main/kernels/new_sg_featurization_sg_emd_kernel.py#L145-L184) adds exponential histogram terms and multiplies by a symmetry kernel.

$$
k(x,x')=a\exp\left(-\frac12\sum_j\frac{(s_j-s'_j)^2}{r_j^2}\right)
\sum_i w_i\exp\left(-\frac{W_1(h_i,h'_i)}{\ell_i}\right).
$$

Here a sets the covariance amplitude, w are positive weights, and r and ℓ are length scales. At distance ℓ the channel contributes 1/e of its initial value. Symmetry can suppress similarity even when histograms match. The exponent uses the one-dimensional distance without squaring it.

Let K be the training covariance, η² the observation noise variance, m a constant mean and k the vector of covariances to a query. Define A=K+η²I.

$$
\mu_*=m+k^\top A^{-1}(y-m\mathbf 1),\qquad
v_f=k_{**}-k^\top A^{-1}k,\qquad
s_y=\sqrt{v_f+\eta^2}.
$$

We solve by Cholesky factorization. The latent variance v excludes observation noise. We add noise for predictive coverage of measured targets. For small k the posterior approaches the constant mean and prior variance. To audit the Gaussian model, we leave lower limits unclipped even if they fall below zero.

The [classifier](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/GP_Classification_pred.py#L76-L142) uses 21 pair channels, 11 symmetry features and an unwhitened variational GP. With a normal latent marginal and a probit link,

$$
p(\mathrm{SC}\mid x)=\Phi\left(\mu_f/\sqrt{1+v_f}\right).
$$

This score plays a different role from the regression SD. Screening decisions also depend on prevalence and measurement conditions.

## 05 Reconstructing the public checkpoints

We froze the files at [a71e4b9](https://github.com/ai-materials-institute/GP-Tc/tree/a71e4b9427f6cdd09b70925c89420c6be538b9fa), read numeric data from pinned files, refitted the scaler on the designated training split and used double-precision CDF distances and dense linear algebra. The [regressor](../../experiments/posterior.py) and [classifier](../../experiments/classifier.py) retain the learned parameters.

| Evaluation | R² | MAE / K | Interpretation |
|---|---:|---:|---|
| Fig. 2, full model | ≈0.93 | Not quoted | Paper |
| Fig. 2, four features | 0.922 | Not quoted | Pruning experiment |
| [Archived four-channel metrics](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/Trained%20Models/Regressor_4-2odr_all-sym/performance_stats.json) | 0.90826 | 3.95338 | Repository |
| [Independent reconstruction](../../evidence/gp.json) | 0.90841 | 3.93917 | 865 rows, MAE difference 0.01421 K |

Against the original GPyTorch class on 96 training and 24 query points, the maximum mean difference was 1.04 × 10⁻¹² K and the SD difference below 6.58 × 10⁻¹⁴ K. A reduced classifier with 64 inducing points and 20 queries differed by at most 3.33 × 10⁻¹⁶ in probability. These small checks support the algebra. The source of residual differences at full size is unresolved.

At 0.50 the classifier gives TP 816, FP 181, TN 112 and FN 38. Accuracy is 80.91%, positive predictive value 81.85%, sensitivity 95.55% and specificity 38.23%. At 0.75, TP falls to 466 and FP to 36. Accuracy, precision by predicted label and recall by true label use different denominators. Read the paper's approximate 82% and 77% in the context of its own Figure 4. See the [threshold series](../../evidence/classification.json).

## 06 Finding 2.93 K in the unit cell

[Tables S6–S9](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf) give a 293.15 K refinement in P4₂/mnm with a=11.4557 Å and c=4.0836 Å. Expanding 4f, 4f, 8i and 4g gives Pt₄Pb₁₂Bi₄ with volume 535.9033 Å³. Our [script](../../experiments/structure.py) uses both pymatgen and direct enumeration of 27 periodic images. Nine neighbors lie within 3.10 Å of the first Pt.

| Neighbor | Distance / Å | Enumeration | Table S9 |
|---|---:|---:|---:|
| Pt1 | 2.81084 | 1 | 1 |
| Bi1 | 2.82523 | 2 | 2 |
| Pb2 | 2.94884 | 2 | 1 |
| Pb1 | 2.98195 | 4 | 4 |

The Pb2 displacements are approximately (2.7861, −0.9659, 0) and (−0.9659, 2.7861, 0) Å. Both versions of the table list one. We leave the multiplicity difference open. The radial check did not replace the model's Voronoi graph.

The refined structure gives a score of **0.7597**, a mean of **2.9339 K** and a predictive SD of **5.0264 K**. The classifier differs slightly from the reported 0.756. The original ICSD input is restricted. Our post-synthesis refinement is a substitute.

The fitted m is 2.96514 K. The posterior correction is −0.03125 K. Latent variance retains 99.76% of the prior value. On this one example the constant alone is 0.0149 K away from the observation, closer than the model's 0.0461 K. Agreement of point estimates calls for a separate test of discrimination across related samples.

## 07 The family and an occupancy control

[Verbitsky et al.](https://doi.org/10.1021/acs.chemmater.6c01826) combine resistivity, magnetization and specific heat. We took refined mixed occupancies from [Tables S1–S2](https://arxiv.org/abs/2606.26258v1), averaged Pb/Bi properties by occupancy and kept all model parameters fixed. This comparison is retrospective.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/assets/family-dark.svg"><img src="../../docs/assets/family.svg" alt="Measured and reconstructed temperatures" width="960"></picture>

| Composition | Classifier | Reconstructed / K | Measured / K |
|---|---:|---:|---:|
| PtPb₃Bi | 0.7597 | 2.934 | 2.98 |
| AuPb₂.₆₈Bi₁.₃₂ | 0.7547 | 2.935 | 4.9 |
| PdPb₂Bi₂ | 0.7548 | 2.848 | 4.2 |
| RhPb₁.₄₈Bi₂.₅₂ | 0.6923 | 2.953 | 3.4 |

The measured order for the three follow-ups is Au > Pd > Rh. The model yields Rh > Au > Pd. Their MAE is 1.255 K versus 1.202 K for constant m. Three positives cannot establish a hit rate for a screening population. The Ni derivative adopts Pnma and serves only as a structural comparison. We assign it no negative label.

For Pd, fix positions and divide 16 mixed sites into eight Pb and eight Bi. Twelve ordered configurations with seed 20261230 give 2.883–3.361 K. Seven exceed the classifier cutoff 0.75. This intervention changes local chemistry and symmetry. No energy weighting or relaxation was applied. The range describes input sensitivity, not statistical uncertainty.

## 08 Interval coverage

The [coverage curve](../../evidence/gp.json) uses central Gaussian intervals for observations. Temperature strata use predicted means. A chemical system is the set of elements, ignoring stoichiometry. This is coarser than a structure family.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/assets/coverage-dark.svg"><img src="../../docs/assets/coverage.svg" alt="Nominal and empirical coverage" width="960"></picture>

| Original test subset | n | MAE / K | Inside nominal 95% interval |
|---|---:|---:|---:|
| All | 865 | 3.939 | 621, 71.8% |
| Prediction ≤10 K | 485 | 1.778 | 447, 92.2% |
| Prediction >10 K | 380 | 6.698 | 174, 45.8% |
| Same element set in training | 671 | 4.082 | 455, 67.8% |
| Element set absent from training | 194 | 3.447 | 166, 85.6% |

The last two groups have mean labels of 21.65 and 7.87 K respectively. The lower MAE could reflect a different temperature distribution. The test set contains 557 distinct element sets. Resampling these clusters with replacement 4,000 times gave a 2.5th–97.5th percentile coverage range of 67.6%–76.0%. It describes sampling variation within this particular held-out population.

## 09 The price of calibration

Inspired by [split conformal inference](https://arxiv.org/abs/2107.07511), we repeatedly split the 865 existing test rows into calibration and evaluation sets by halving the element groups. The same system cannot appear on both sides of a split. Use the ⌈0.95(n+1)⌉th smallest absolute residual as half-width, or normalize by s and multiply back afterward. The band method estimates the quantile separately on either side of predicted 10 K. Each column below is a median over 100 splits.

| Method | Coverage | Mean full width / K | Coverage >10 K | Interval score / K, lower is better |
|---|---:|---:|---:|---:|
| Gaussian | 71.90% | 9.38 | 45.19% | 83.51 |
| Pooled absolute residual | 95.08% | 32.77 | 89.55% | 51.65 |
| SD-scaled residual | 95.01% | 40.05 | 88.74% | 54.73 |
| Predicted-temperature bands | 95.30% | 26.37 | 95.71% | 40.84 |

The score is the full width plus 40 times the distance outside the nearer endpoint. The band method allocates width to harder cases. We proposed it after inspecting these data. Grouped observations may violate exchangeability, and repeated splits do not provide 100 independent external validations. See [calibration.py](../../experiments/calibration.py).

## 10 What to freeze next

Hold out later papers and distinct prototypes. Complete binning, scaling, feature selection and calibration before opening the outer test set. Compare a constant, nearest neighbors, a composition baseline and four-channel and full GPs. Report all candidates, unmeasured entries, hits per fixed budget, within-family ranking, conditional coverage and width. If intervals are too wide to rank samples, prioritize better structural evidence.

For SrNiO₂, 51.5 ± 4.16 K and 0.67 are predictions. The [older structure abstract](https://doi.org/10.1002/zaac.19764260207) and [IUCr](https://it.iucr.org/A/ch2o3v0001/sgtable2o3o063/) point to orthorhombic Cmcm. The paper also discusses tetragonal P4/mmm. Verify the input structure before treating the number as phase-specific. The available evidence does not establish a measured transition at this temperature. See the [reproduction guide](../../experiments/README.md).

## 11 Second review of ranking probabilities

The [paired checkpoint test](benchmark.md) reuses all 865 rows. GP21 reduces MAE by 0.358 K and covers 708 observations instead of 621, with 6.06 K more mean interval width. On the fixed subset where GP4 predicts at most 10 K, coverage increases while the interval score worsens from 20.98 to 23.95 K.

GP21 ranks the means of Au, Pd and Rh correctly. Yet its Au−Pd mean is only 0.000276 K and its probability of a positive difference is about 50.001%. The joint covariance gives probabilities for all six orders. Switch between latent and observation distributions in the [comparison](https://felixjiashengfu.github.io/aimi-materials-observatory/en/benchmark.html). The [ordering study](ordering.md) extends the 12 draws in section 07 to every assignment in the fixed cell.
