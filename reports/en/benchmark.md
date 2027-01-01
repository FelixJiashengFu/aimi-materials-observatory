# Model comparison | How much confidence does a correct ranking deserve?

[中文](../zh/benchmark.md) · **English** · [Interactive comparison](https://felixjiashengfu.github.io/aimi-materials-observatory/en/benchmark.html) · [Overview](../../README.en.md) · [Reproduce](../../experiments/README.md)

> With all 21 pair channels, the released regressor reduces mean absolute error from **3.939 to 3.581 K** on the same 865 test rows. Its three means rank Au, Pd and Rh correctly. Yet only 0.000276 K separates first and second place. After accounting for covariance and observation noise, this model assigns **19.13%** probability to the measured order.

## 01 Fix the experimental comparison

[Verbitsky et al.](https://doi.org/10.1021/acs.chemmater.6c01826) report three new superconductors in the PtPb₃Bi structure type. The values below follow [pp. 9–13, Table 1 and Table S2 of the preprint](https://arxiv.org/abs/2606.26258v1). We keep the authors’ summary transition temperatures. All three were known before this retrospective comparison.

| Crystal | Measured Tc / K | Hc₂ ∥ c / kOe | Hc₂ ⟂ c / kOe | Anisotropy | ΔCp/(γTc) |
|---|---:|---:|---:|---:|---:|
| AuPb₂.₆₈Bi₁.₃₂ | 4.9 | 30 | 25 | 1.2 | 1.50 |
| PdPb₂Bi₂ | 4.2 | 24 | 19 | 1.3 | 1.58 |
| RhPb₁.₄₈Bi₂.₅₂ | 3.4 | 22 | 15 | 1.5 | 1.60 |

**Reading the table.** The authors followed the 50% resistivity drop under field and extrapolated the upper critical fields to zero temperature with a WHH fit. For Pd, 24/19 gives about 1.26, or 1.3 at the reported precision. Susceptibility in 5 Oe parallel to c and specific heat provide additional evidence for bulk superconductivity. The heat-capacity analysis estimates γ at 50 kOe and 1.8–2.3 K. The authors flag artifacts in some curves. Different field orientations and observables belong to the same study. [Measurement record](../../evidence/family-conditions.json)

## 02 What changes between checkpoints?

Both [GP‑Tc checkpoints](https://github.com/ai-materials-institute/GP-Tc/tree/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/Trained%20Models) use 11 site-symmetry features. GP4 uses histogram indices 13, 18, 26 and 30. GP21 takes [all pair channels from 10 through 30](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/sc_train_gp-main/replication/scripts/train_models_10_06_25_part2.py#L135-L143). Neither uses single-site or three-site histograms. Noise, kernel scales, channel weights and constant means change too. The comparison cannot isolate the effect of adding 17 channels.

The [independent implementation](../../experiments/regression.py) splits 4,325 positive-temperature records into 3,460 training and 865 test rows with seed 2. Training rows alone determine the histogram scaling. A double-precision Cholesky solve gives the posterior. We retain the Gaussian observation intervals including negative lower bounds. The target is temperature conditional on a recorded transition. These records cannot estimate the discovery rate among untested compounds.

## 03 Compare the same rows

| Method | Row MAE / K | System-balanced MAE / K | R² | Follow-up MAE / K |
|---|---:|---:|---:|---:|
| Training median, 7.2 K | 15.662 | 11.921 | −0.212 | 3.033 |
| GP4 constant, 2.9651 K | 16.458 | 12.151 | −0.400 | 1.202 |
| GP21 constant, 3.1519 K | 16.381 | 12.091 | −0.390 | 1.015 |
| Composition neighbors | 4.011 | 3.782 | 0.897 | 3.840 |
| GP4 kernel neighbors | 4.393 | 3.898 | 0.890 | 1.811 |
| GP4 | 3.939 | 3.548 | 0.908 | 1.255 |
| GP21 | 3.581 | 3.137 | 0.920 | 0.963 |

**Neighbors.** The composition baseline uses L₁ distance between elemental atomic-fraction vectors. The kernel baseline uses one minus GP4 covariance divided by its prior variance, which incorporates learned scales. Both average the five closest training labels, including all ties within 10⁻¹² of the fifth distance. Composition ties expanded 358 queries beyond five neighbors.

**Weighting.** A row average gives more weight to chemical systems with many records. Averaging within each element set first and giving all 557 sets equal weight preserves the main difference between regressors. As in the first study, the grouping includes every element symbol in the formula, including one explicitly zero Pb coefficient. That coefficient contributes zero mass to the composition distance. A set of elements does not specify a structure type.

Subtract GP4 absolute error from GP21 absolute error on each row. Errors fall on 466 rows and rise on 399. We sampled 557 element sets with replacement 4,000 times, retaining row multiplicities and pairing, with seed 20261231. The mean difference was **−0.358 K** and the 2.5th and 97.5th percentiles were **−0.565 and −0.152 K**. These percentiles omit model-selection effects and sample bias.

## 04 Rank and resolution

<picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/assets/ranking-dark.svg"><img src="../../docs/assets/ranking.svg" alt="Means and measurements for three members, with the probabilities of all six rankings" width="960"></picture>

| Member | Measured / K | GP4 / K | GP21 / K | GP21 observation SD / K |
|---|---:|---:|---:|---:|
| Pt, original lead | 2.98 | 2.9339 | 3.3113 | 10.429 |
| Au | 4.9 | 2.9355 | 3.209475 | 10.422 |
| Pd | 4.2 | 2.8476 | 3.209200 | 10.421 |
| Rh | 3.4 | 2.9532 | 3.192100 | 10.434 |

Only the last three rows enter the ranking. GP4 gets one of three pairs right and GP21 gets all three. The GP21 span is **0.01738 K**, about **1.16%** of the measured span. Extra digits let readers audit the order. They convey no extra experimental precision or confidence.

Predictions from the same regressor are correlated. Let Σf be the latent covariance of the three queries and Σy the observation covariance. K is the training kernel and the star marks query points. The matrix D forms two consecutive differences.

$$
\Sigma_f=K_{**}-K_{*X}(K+\eta^2I)^{-1}K_{X*},\quad \Sigma_y=\Sigma_f+\eta^2I,\qquad
D=\begin{pmatrix}1&-1&0\\0&1&-1\end{pmatrix}.
$$

$$
Y\sim\mathcal N(\mu,\Sigma_y),\quad DY\sim\mathcal N(D\mu,D\Sigma_yD^\top),\quad
P(\mathrm{Au}>\mathrm{Pd}>\mathrm{Rh})=P((DY)_1>0,(DY)_2>0).
$$

We evaluate a one-dimensional conditional integral for each of the six orders. Under GP21 the difference Au−Pd has mean 0.000276 K and SD 11.856 K. The probability of a positive difference is about 50.001%. **The measured order receives 19.13%, with 19.06% for its exact reverse.** The two adjacent differences share Pd, so multiplying their marginal probabilities would discard dependence. Removing independent observation noise gives the measured order 19.21%.

These numbers describe the frozen joint predictive distribution. Selecting a direction after reading the measurements does not give a prospective hit rate. Three examples cannot estimate general ranking skill.

## 05 The cost of wider intervals

| Fixed subset | Rows | GP4 hits | GP21 hits | Mean width / K, 4 → 21 | Interval score / K, 4 → 21 |
|---|---:|---:|---:|---:|---:|
| All | 865 | 621 | 708 | 9.38 → 15.44 | 83.83 → 65.18 |
| GP4 predicts ≤10 K | 485 | 447 | 474 | 10.96 → 19.16 | 20.98 → 23.95 |
| GP4 predicts >10 K | 380 | 174 | 234 | 7.36 → 10.69 | 164.04 → 117.80 |
| Element sets absent from training | 194 | 166 | 182 | 13.28 → 24.99 | 65.63 → 44.50 |

All intervals target 95%. Each row holds its sample fixed across models. Defining the high band by GP21 instead gives 373 rows, of which 233 fall inside GP21 intervals. Changing denominators changes the question.

The interval score penalizes width and distance beyond either endpoint. For lower bound l, upper bound u and observation y, α denotes the nominal miss probability and the positive part sets negative values to zero.

$$
\mathrm{IS}_\alpha=(u-l)+\frac{2}{\alpha}\left[(l-y)_++(y-u)_+\right].
$$

In the low band wider intervals capture 27 more observations but score worse. Overall coverage rises from 71.8% to 81.8%, still short of 95%. This table averages a full test split. The earlier [calibration pilot](gp-tc.md) reports medians of averages over repeated half-splits.

## 06 What can be reproduced?

The [comparison script](../../experiments/benchmark.py) matches both archived test-prediction arrays to local labels, recovering MAEs of 3.95338 and 3.60655 K. Absolute differences between our predictions and the archived arrays average 0.156 and 0.165 K, with maxima of 1.361 and 1.478 K. On a 96-training-point, 24-query check, means from both independent calculations agree with the original double-precision GPyTorch class to within 2×10⁻¹² K. The cause of the full-run discrepancy remains open.

The [numerical record](../../evidence/benchmark.json) retains covariance matrices, six rankings, seven subsets and six nominal levels. The [ordering experiment](ordering.md) tests the choice to represent disorder by average occupancy. Future external tests should specify compounds, phase identity, measurement criteria and a useful minimum temperature difference before inspecting predictions.
