# Lattice & Evidence | From a superconducting transition to a structural family

[中文](README.md) · **English** · [Interactive research site](https://felixjiashengfu.github.io/aimi-materials-observatory/en/) · [Change log](TRACKING.md) · [Reproduce the results](experiments/README.md) · [References](REFERENCES.md)

[![Lattice and Evidence. PtPb₃Bi published at 2.93 K, measured at 2.98 K and recomputed at 2.934 K, beside the nine neighbors of Pt](docs/assets/cover.svg)](https://felixjiashengfu.github.io/aimi-materials-observatory/en/)

<a href="https://felixjiashengfu.github.io/aimi-materials-observatory/en/"><img src=".github/site.svg" width="172" height="36" alt="Open the study site"></a> <a href="https://felixjiashengfu.github.io/aimi-materials-observatory/en/ordering.html"><img src=".github/lab.svg" width="124" height="36" alt="Swap atoms"></a> <a href="https://github.com/FelixJiashengFu/aimi-materials-observatory#start-of-content" title="Open the repository and select Star at the top right"><img src=".github/star.svg" width="192" height="36" alt="Star on GitHub · aimi-materials-observatory"></a>

**Issue 02 · 31 December 2026.** A model predicted the transition temperature of PtPb₃Bi within 0.05 K of experiment. Three compounds containing Au, Pd and Rh followed. Can a model rank them? This independent study of [four public Cornell AI‑MI projects](https://github.com/ai-materials-institute) brings the original papers, code and reproducible calculations together.

**This issue.** The four-channel reconstruction gives 2.9339 K for Pt but misorders the three follow-ups. The model with all 21 pair channels ranks the means correctly, yet they span only **0.0174 K** against **1.50 K** in experiment. Accounting for posterior covariance and observation noise gives the measured order just **19.13%** probability. Enumerating the 16 mixed sites in PdPb₂Bi₂ then tests which orderings the models can distinguish.

> Curated independently by Jiasheng Fu. No affiliation with Cornell, AI‑MI or the original authors is implied. The site distinguishes author measurements, author predictions, our calculations and proposals. Sources were checked through 2026-12-31. We did not synthesize crystals, perform low-temperature measurements or retrain a foundation model.

## Four questions, four answers

| Question | What the recalculation shows | Evidence |
|---|---|---|
| After the PtPb₃Bi hit, can the four-channel model separate three relatives? | Measurements span 1.50 K, the model spans **0.106 K** and gets the order wrong | [Family test](#family) |
| With 21 channels the order is right. Is the model confident? | The measured order has **19.13%** probability, its exact reverse 19.06% | [Ranking probabilities](reports/en/benchmark.md) |
| Can the models tell when Pb and Bi trade places? | 1,674 inequivalent arrangements give only **222** distinct input sets | [Site ordering](reports/en/ordering.md) |
| Do nominal 95% intervals cover 95%? | 71.8% overall and **45.8%** for predictions above 10 K | [Interval calibration](#intervals) |

## Two experiments to try

<table>
<tr>
<td width="50%" valign="top"><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/en/ordering.html"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/preview/ordering-en-dark.webp"><img src=".github/preview/ordering-en-light.webp" alt="Site-ordering lab with two cell layers and the readings of three models" width="480"></picture></a></td>
<td width="50%" valign="top"><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/en/benchmark.html"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/preview/benchmark-en-dark.webp"><img src=".github/preview/benchmark-en-light.webp" alt="Model comparison lab with measured and predicted temperatures and six ranking probabilities" width="480"></picture></a></td>
</tr>
<tr>
<td valign="top"><b>Can the model see a two-atom swap?</b><br>Trade Pb and Bi among 12,870 assignments and compare three potentials on 1,674 symmetry-distinct representatives.<br><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/en/ordering.html">Open the lab</a> · <a href="reports/en/ordering.md">Research notes</a></td>
<td valign="top"><b>How much confidence does a correct ranking deserve?</b><br>Inspect six rankings, seven methods and interval widths across 865 held-out rows.<br><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/en/benchmark.html">Open the lab</a> · <a href="reports/en/benchmark.md">Research notes</a></td>
</tr>
</table>

[Offline reading and export](site/README.md) · [Four-page brief source](site/brief.typ) · [Data dictionary](evidence/README.md) · [Version snapshot](evidence/updates-2026-12-31.json)

## Reports and interactive experiments

| Project | Question | Reports | Interactive pages |
|---|---|---|---|
| [sci-llm](https://github.com/ai-materials-institute/sci-llm/tree/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4) | Was the number actually measured? | [中文](reports/zh/sci-llm.md) · [English](reports/en/sci-llm.md) | [Test eight responses](https://felixjiashengfu.github.io/aimi-materials-observatory/en/sci-llm.html) · [中文](https://felixjiashengfu.github.io/aimi-materials-observatory/sci-llm.html) |
| [GraphletDatabase](https://github.com/ai-materials-institute/GraphletDatabase/tree/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623) | How can we compare two local environments? | [中文](reports/zh/graphlet-database.md) · [English](reports/en/graphlet-database.md) | [Bins and channels](https://felixjiashengfu.github.io/aimi-materials-observatory/en/graphlet-database.html) · [中文](https://felixjiashengfu.github.io/aimi-materials-observatory/graphlet-database.html) |
| [GP-Tc](https://github.com/ai-materials-institute/GP-Tc/tree/a71e4b9427f6cdd09b70925c89420c6be538b9fa) | How informative is the prediction? | [中文](reports/zh/gp-tc.md) · [English](reports/en/gp-tc.md) | [Interval explorer](https://felixjiashengfu.github.io/aimi-materials-observatory/en/gp-tc.html) · [中文](https://felixjiashengfu.github.io/aimi-materials-observatory/gp-tc.html) |
| [nequix fork](https://github.com/ai-materials-institute/nequix/tree/e997361234f7707e316904057fa1f77a36d2a4fa) | Are energy, force and curvature internally consistent? | [中文](reports/zh/nequix.md) · [English](reports/en/nequix.md) | [Displace an atom](https://felixjiashengfu.github.io/aimi-materials-observatory/en/nequix.html) · [中文](https://felixjiashengfu.github.io/aimi-materials-observatory/nequix.html) |

Start with the nine neighbors around Pt for the crystal chemistry, or jump to [coverage](#intervals) and the [independent posterior](experiments/regression.py) to audit the numerical claims. The [tracker](https://felixjiashengfu.github.io/aimi-materials-observatory/en/tracking.html) compares five upstream heads.

## Contents

[01 Discovery](#discovery) · [02 Scope](#scope) · [03 Crystal](#crystal) · [04 Channels](#channels) · [05 Posterior](#posterior) · [06 Family](#family) · [07 Intervals](#intervals) · [08 Literature](#literature) · [09 Forces](#forces) · [10 Research agenda](#next) · [11 Reproduction](#reproduce)

<a id="discovery"></a>
## 01 The experimental starting point

[Lesser et al. in Nature Materials](https://doi.org/10.1038/s41563-026-02819-9) used GP‑Tc to screen local crystal environments. They chose PtPb₃Bi with a classification score of 0.756 and predicted a transition at 2.93 K. Their specimen underwent a transition around **2.98 K**. Figure 4c shows susceptibility and Figure 4d adds transport. Together they help distinguish a bulk transition from a narrow conducting path. See [Supplement VI.D](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf) for demagnetization and field dependence.

### Follow-up 01. How much does the criterion matter?

An [independent preprint by Srivastava et al.](https://arxiv.org/abs/2604.04653v1) reports three transitions on polycrystalline PtPb₃Bi. We retain the printed parentheses and separate the criteria in Figure 1 and the supplement.

| Sample and criterion | Reported transition / K | Absolute gap from the published 2.93 K / K |
|---|---:|---:|
| Original single crystal, susceptibility and transport | 2.98 | 0.05 |
| Other team, polycrystal, resistive offset | 3.08(1) | 0.15 |
| Same polycrystalline study, magnetization at 1 mT | 3.01(1) | 0.08 |
| Same polycrystalline study, zero-field heat capacity | 2.96(4) | 0.03 |

The central estimates in the polycrystalline study span 0.12 K. This measures variation across criteria. It is neither a measurement uncertainty nor three independent discoveries. Define the experimental endpoint before revealing the prediction. The main comparison below retains 2.98 K. See [structured records](evidence/criteria.json).

### Publication and discovery order

| Date | Public evidence | Interpretation |
|---|---|---|
| From October 2025 | [GP‑Tc preprint history](https://arxiv.org/abs/2510.07373v3) | Structural encoding, probabilistic screening and the Pt result |
| 24 June and 19 August 2026 | [Family preprint](https://arxiv.org/abs/2606.26258v1) and [Chemistry of Materials paper](https://doi.org/10.1021/acs.chemmater.6c01826) | Chemical substitution extended the lead to Au, Pd and Rh |
| 16 December 2026 | [GP‑Tc journal paper](https://doi.org/10.1038/s41563-026-02819-9) and [peer review](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM2_ESM.pdf) | The authors explain the link between ranking and chemical exploration |

The family study appeared online before the journal version of GP‑Tc. Response 5 clarifies the chronology. The three uncatalogued compositions could not have been named hits on the original ICSD ranking.

<a id="scope"></a>
## 02 What the projects establish

[Cornell's research program](https://aimi.cornell.edu/research/) extends to soft materials, synthesis and infrastructure. Here we focus on four repositories. The sequence below is an independent validation design. The repositories do not ship as an integrated end-to-end program.

| Source | What it establishes | What remains to check |
|---|---|---|
| Papers, figures and conditions | A prior measurement | Phase, criterion, measurement floor |
| CIFs, occupancies and attributes | Similar local environments | Shared grids, periodic images, bounds |
| Histogram and symmetry GPs | Classification and Tc distributions | Calibration, holdouts, prevalence |
| Equivariant potential | Mechanical response at one geometry | Relaxation, supercells, first principles |
| Magnetism, transport, heat capacity | Evidence for a bulk transition | Replicates, phase identity and impurities |

The GP‑Tc paper describes Edison for precedent search. See its own [precendent_search directory](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/precendent_search/README.md). The `sci-llm` scorers help evaluate that kind of task without establishing that those exact scripts were used. Nequix has separate authors and training data and supplies a mechanical check here.

<a id="crystal"></a>
## 03 Expanding four sites into twenty atoms

The room-temperature PtPb₃Bi refinement is tetragonal P4₂/mnm, group 136. With a=b=11.4557 Å and c=4.0836 Å, expansion of 4f, 4f, 8i and 4g gives 4 Pt, 12 Pb and 4 Bi atoms. The cell contains four formula units and has volume 535.9033 Å³, consistent with 535.90(6) Å³ in Table S6.

Our [reconstruction](experiments/structure.py) uses Table S7 coordinates, pymatgen and a separate 3 × 3 × 3 image enumeration. A 3.10 Å sphere around the first Pt yields four distance shells. Rotate the [interactive shell](https://felixjiashengfu.github.io/aimi-materials-observatory/en/#crystal-view) or inspect [its displacement vectors](evidence/ptpb3bi.json).

| Contact | Distance / Å | Enumeration | Table S9 |
|---|---:|---:|---:|
| Pt–Pt1 | 2.81084 | 1 | 1 |
| Pt–Bi1 | 2.82523 | 2 | 2 |
| Pt–Pb2 | 2.94884 | 2 | 1 |
| Pt–Pb1 | 2.98195 | 4 | 4 |

All distances agree with the tabulated refinement. At 2.94884 Å the displacements exchange their x and y components. The table of selected distances gives multiplicity one. We preserve the difference pending clarification of the counting convention. The radial enumeration only checks coordinates. The GP code still uses its Voronoi definition.

<a id="channels"></a>
## 04 What changes between 79 and 67 channels?

Site graphlets encode single atoms, pairs encode neighboring contacts and triplets contain a center and two neighbors. For example, changing where elements sit can alter the distribution of absolute electron-affinity differences at fixed composition. A histogram can preserve multiple peaks hidden by the mean. This descriptor cannot establish a microscopic pairing mechanism.

[Graphlet‑MP](https://doi.org/10.5281/zenodo.20532978) encodes ten elemental attributes in 10+21+48=79 channels. The [GP‑Tc table](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/FEATURE_INDEX_MAPPING.md) lists 10+21+36=67. The extra 12 channels are third-order skewness statistics. Each histogram stores 20 centers and heights. The 11 site-symmetry features are separate.

| Selected pair channel | GP‑Tc index | Index in our 79-channel run |
|---|---:|---:|
| Absolute electron-affinity difference | 13 | 15 |
| Mean atomic weight | 18 | 3 |
| Mean periodic-table column | 26 | 10 |
| Distance | 30 | 74 |

Map by feature name and verify the centers. On a shared increasing grid x with normalized masses p and q, the mass crossing each boundary equals the cumulative imbalance.

$$
W_1(p,q)=\sum_{i=1}^{B-1}(x_{i+1}-x_i)\left|\sum_{j=1}^{i}(p_j-q_j)\right|.
$$

Eight inputs based on Si, Ge, NaCl and MgO gave a tensor of shape 8 × 79 × 20 × 2. Independent CDF sums differed from the transport library by at most 7.11 × 10⁻¹⁵. Matching channels and test parameters with the symmetry factor disabled gave a maximum kernel discrepancy of 2.22 × 10⁻¹⁶. Translation and supercell expansion leave Si unchanged. The selected channels also miss a genuine deformation from 5.43 to 5.45 Å. One observation checks invariance and the other reveals finite resolution. See the [matrices and bin experiment](evidence/graphlets.json).

The [Zenodo manifest audit](evidence/zenodo.json) matched 149,082 graphlet files to 149,082 histograms with no unpaired identifiers. It verifies the listing and its checksum. The roughly 62 GB of expanded JSON were not individually validated.

<a id="posterior"></a>
## 05 Class scores, means and predictive widths

The [3DSC paper](https://doi.org/10.1038/s41597-023-02721-y) explains the difficulties of pairing measured temperatures with structures. Artificial doping can change occupancies without relaxing neighboring coordinates. GP‑Tc filters inconsistent proxies. Classification uses 5,733 labels while regression uses 4,325 positive transitions. The regression mean does not by itself estimate the probability of superconductivity.

The GP adds weighted exponentials of per-channel W₁ distances and multiplies by a radial basis kernel for site symmetry. Let k denote covariance with the training structures, m the constant mean, K the training covariance and η² the observation noise variance.

$$
A=K+\eta^2 I,\qquad \mu_*=m+k^\top A^{-1}(y-m\mathbf1),\qquad
s_y^2=k_{**}-k^\top A^{-1}k+\eta^2.
$$

Small cross-covariances imply little correction to m and little variance contraction. An accurate-looking number can therefore carry little structure-specific information.

| Source | Result | Scope |
|---|---|---|
| [Published Figure 2](https://doi.org/10.1038/s41563-026-02819-9) | Full model R² ≈ 0.93, pruned four 0.922 | Model and feature selection study |
| [Archived metrics](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/Trained%20Models/Regressor_4-2odr_all-sym/performance_stats.json) | R² 0.90826, MAE 3.95338 K | Four histograms plus all symmetry features |
| [Our posterior](evidence/gp.json) | R² 0.90841, MAE 3.93917 K | 3,460 training and 865 test rows, seed 2 |
| [Our classifier](evidence/classification.json) | AUROC 0.8197, Brier 0.1433 | 4,586 training and 1,147 test rows, frozen inducing locations |

On reduced problems the double-precision calculation agrees with upstream GPyTorch to about 10⁻¹² K in mean and below 10⁻¹⁵ in class probability. Small full-size differences from archived statistics remain unexplained. See the [derivation and numerical checks](reports/en/gp-tc.md).

<a id="family"></a>
## 06 After Pt, which member has the highest transition?

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/family-dark.svg"><img src="docs/assets/family.svg" alt="Four experiments and retrospective reconstructions with a constant reference" width="960"></picture>

Green dots are [Pt measurements](https://doi.org/10.1038/s41563-026-02819-9) and the [Au, Pd and Rh results](https://doi.org/10.1021/acs.chemmater.6c01826). Orange squares are retrospective calculations using the [refined coordinates and occupancies](https://arxiv.org/abs/2606.26258v1). The measured temperatures of the three follow-ups were withheld from the prediction calculations.

| Refined composition | Class score | Mean / K | Predictive SD / K | Measured / K |
|---|---:|---:|---:|---:|
| PtPb₃Bi | 0.7597 | 2.934 | 5.026 | 2.98 |
| AuPb₂.₆₈Bi₁.₃₂ | 0.7547 | 2.935 | 5.026 | 4.9 |
| PdPb₂Bi₂ | 0.7548 | 2.848 | 5.000 | 4.2 |
| RhPb₁.₄₈Bi₂.₅₂ | 0.6923 | 2.953 | 5.015 | 3.4 |

**Compare the constant.** For Pt, m=2.96514 K and the posterior correction is −0.03125 K. The latent variance is still 99.76% of its prior value. The original experimental lead is valuable, but a single close result cannot establish precise temperature prediction.

**Compare rankings.** The three follow-ups rank Au > Pd > Rh by experiment and Rh > Au > Pd in GP4. The MAE is 1.255 K for the regressor and 1.202 K for its constant mean. Three known positives cannot estimate the discovery rate or invalidate the motif as a chemical lead.

**The first occupancy pilot.** Holding PdPb₂Bi₂ positions fixed, we assigned 16 mixed sites to eight Pb and eight Bi atoms. Twelve random ordered configurations gave 2.883–3.361 K. Seven exceeded 0.75 in classification. Chemistry and symmetry both changed. There was no relaxation or Boltzmann weighting. This is a sensitivity range. The Ni derivative formed a different Pnma structure, which cannot serve as a negative superconductivity label on that basis.

### Follow-up 02. Can the model resolve two temperatures?

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/ranking-dark.svg"><img src="docs/assets/ranking.svg" alt="GP21 versus measurement and probabilities for the six possible orders" width="960"></picture>

The [second regressor on the same split](reports/en/benchmark.md) puts Au, Pd and Rh at 3.209475, 3.209200 and 3.192100 K. The mean Au−Pd gap is only 0.000276 K, with about 50.001% probability of a positive gap. The trivariate distribution assigns the observed order 19.13% and its exact reverse 19.06%. The extra digits let readers audit the ordering. [Covariance and all six rankings](evidence/benchmark.json)

### Swap Pb and Bi at fixed composition

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/ordering-dark.svg"><img src="docs/assets/ordering.svg" alt="Layer maps and model outputs for two symmetry-distinct arrangements" width="960"></picture>

The [ordering study](reports/en/ordering.md) covers every assignment of eight Pb and eight Bi atoms within the fixed 20-site cell. Each assignment receives its own pair histograms and symmetry features. Each of three potentials evaluates 1,674 distinct representatives and relaxes the original 12 draws plus two arrangements retaining parent symmetry at fixed lattice vectors. The 1,674 representatives reduce to just **222** distinct combinations of GP inputs. Arrangements 5369 and 4D99 match on both regressors and the classifier, yet differ in MP‑1 energy by 11.547 meV/atom. We selected this extreme contrast. It cannot estimate how common the effect is.

**A coordinate check.** The fractional positions 0.99999998 and 0.00000002 are just 0.00000004 apart across a periodic boundary. Direct subtraction in the original site comparison makes them appear far apart. Across 14 MP‑1 relaxations the median absolute change in GP21 mean falls from 1.52397 to 0.00126 K when only query-side site matching uses nearest periodic images. Applying the upstream extractor after a common translation of all atoms reproduces the nearest-image vectors on all 42 relaxed cells. [Switch the matching rule](https://felixjiashengfu.github.io/aimi-materials-observatory/en/ordering.html#boundary)

<a id="intervals"></a>
## 07 Uncertainty where ranking matters most

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/coverage-dark.svg"><img src="docs/assets/coverage.svg" alt="Empirical versus nominal coverage by predicted temperature" width="960"></picture>

We compared noisy Gaussian predictive intervals with observed values. At nominal 95%, only **621 of 865, or 71.8%**, were covered. A 4,000-replicate bootstrap over the 557 element sets in the test sample gave the 2.5th and 97.5th percentiles of coverage as 67.6% and 76.0%.

| Predicted mean | n | MAE / K | Mean predicted SD / K | Actual coverage at 95% |
|---|---:|---:|---:|---:|
| ≤10 K | 485 | 1.78 | 2.80 | 447 / 485, 92.2% |
| >10 K | 380 | 6.70 | 1.88 | 174 / 380, 45.8% |

The higher prediction band has smaller average uncertainty and larger actual error. This describes the specific checkpoint and split. It cannot estimate a success rate for high-temperature candidates in ICSD. The 10 K boundary is one of the paper's screening thresholds.

In [100 exploratory calibration splits](experiments/calibration.py), we divided the original test set into disjoint calibration and evaluation groups by element set. We used residual quantiles inspired by [split conformal prediction](https://arxiv.org/abs/2107.07511). Columns below are medians across splits. Width is the full distance between endpoints.

| Method | Coverage | Mean full width / K | Coverage above 10 K |
|---|---:|---:|---:|
| Original Gaussian | 71.90% | 9.38 | 45.19% |
| Common half-width | 95.08% | 32.77 | 89.55% |
| Scaled by predicted SD | 95.01% | 40.05 | 88.74% |
| Predicted-temperature bands | 95.30% | 26.37 | 95.71% |

The band method merits a blinded evaluation. Its cost is concrete, with the mean width increasing from roughly 9 K to 26 K. We proposed it after inspecting this population. The splits reuse historical data and cannot guarantee coverage after a distribution change.

### Read coverage alongside width

On the same 865 rows GP21 has an MAE of 3.581 K versus 3.939 K for GP4. Their nominal 95% intervals cover 708 and 621 measurements with mean full widths of 15.44 and 9.38 K. Among rows where GP4 predicts at most 10 K, GP21 captures 27 more observations but has a worse interval score after the width penalty. [Explore the seven paired subsets](https://felixjiashengfu.github.io/aimi-materials-observatory/en/benchmark.html#test-title)

<a id="literature"></a>
## 08 One number can support opposite claims

A specimen that showed no transition down to 2 K cannot be assigned a transition at 2 K. If a search returned no article, even the measurement floor is unknown. Store Tc, Tcn and unknown separately with phase, field, criterion and source.

We ran eight synthetic cases through the [sci-llm scorer](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/score_web_search_csv_format.py#L193-L267). For a reference of 10 K, guessing 10.009 K earned two points and 10.011 K earned one. Returning 10 and 99 together still earned two. No row supplied citations. This score measures class and value. Source support requires another test.

The [SuperCon extraction snapshot](https://huggingface.co/datasets/kilian-group/supercon-extraction/tree/b5e3e12d2354540dfc88d859c2cf105afcfb53f7) yielded 31,761 properties across 1,329 identifiers, including 2,291 nonblank methods and 174 figure or table locations. Chemical formulas need no units and text claims need no figure numbers. Field coverage is distinct from correctness. See [all eight cases and counts](evidence/scoring.json).

For SrNiO₂, **51.5 ± 4.16 K is a prediction**. The article's tetragonal descriptor sits uneasily beside CmCm. The [1976 structure record](https://doi.org/10.1002/zaac.19764260207) gives Cmcm, [International Tables](https://it.iucr.org/A/ch2o3v0001/sgtable2o3o063/) number 63, orthorhombic. Verify the actual phase and coordinates before comparing against P4/mmm.

<a id="forces"></a>
## 09 Curvature as a separate physical test

[Nequix](https://arxiv.org/abs/2508.16067v2) models atomic energy contributions with equivariant operations. Forces are negative energy gradients and the Hessian is the negative force derivative. [PFT at ICML](https://proceedings.mlr.press/v306/koker26a.html) samples Hessian columns for supervision. Table 1 shows co-training reduces maximum phonon frequency MAE from 24 to 12 K in temperature-equivalent units. Table 4 shows that removing co-training lowers a separate stability-classification F1 from 0.751 to 0.301.

Displacing the first Si atom in a 5.43 Å diamond lattice by ±0.005 Å lets us check automatic differentiation against the force difference divided by 0.010 Å. We separately evaluated the fixed PtPb₃Bi refinement.

| Weights | Si autodiff / eV Å⁻² | Force difference / eV Å⁻² | PtPb₃Bi max force / eV Å⁻¹ |
|---|---:|---:|---:|
| MP‑1 | 11.62322 | 11.62387 | 0.32684 |
| MP‑1 PFT | 13.06272 | 13.06285 | 0.29521 |
| PFT without co-training | 13.22390 | 13.22417 | 0.16057 |

All three maxima occur on Pb. We have no matched DFT reference. A lower residual alone cannot prove stability, and one curvature cannot yield a phonon dispersion or electron–phonon coupling. See [fork results](evidence/nequix.json), [parent results](evidence/nequix-parent.json) and [Pt forces](evidence/forces.json).

<a id="next"></a>
## 10 What would change this assessment?

| Question | Controls | Decision rule |
|---|---|---|
| Can we rank related compounds? | Constant, neighbors, composition, four-channel and full GP | Hold out by prototype and publication date, compare order and errors |
| Can intervals guide experiments? | Gaussian, pooled, scaled and band calibration | Require conditional coverage and useful width before prioritizing by mean |
| Are citations faithful? | Blind dual review of 60 positives, floors and unresolved cases in total | Require specimen, condition, value and source jointly |
| Why does mixing matter? | Larger cells, composition variation, local probes and DFT forces | Separate geometry from symmetry and retain alternatives when rankings change |
| Can phonons screen independently? | Matched DFT forces, step sizes and supercells | Defer exclusion if a soft mode depends strongly on settings |

[AutoSuperCon](https://arxiv.org/abs/2611.15627) could extend the evidence pool, [primitive-cell response](https://arxiv.org/abs/2610.23545) can probe supercell error, and [orbital screening](https://arxiv.org/abs/2608.02426) provides a comparator for conventional coupling. These external preprints have not been integrated into our calculations. The agenda is independent of the institute.

<a id="reproduce"></a>
## 11 Reproduction and tracking

```bash
git clone https://github.com/FelixJiashengFu/aimi-materials-observatory.git
cd aimi-materials-observatory
python3 scripts/verify.py
python3 scripts/check_updates.py
```

The first Python command checks the evidence, parallel reports, links and pages offline. The second reads public sources and lists changes against the pinned snapshot. The site can also compare the five upstream repositories on demand. New commits require scientific review before any conclusion changes.

| Material | Entry |
|---|---|
| Computational environments, input files and tolerances | [Reproduction guide](experiments/README.md) |
| Dates, full SHAs and evidence | [Version lock](evidence/sources.json) · [References](REFERENCES.md) · [Results](evidence/) |
| Review questions and dated records | [Research log](TRACKING.md) · [Live check](https://felixjiashengfu.github.io/aimi-materials-observatory/en/tracking.html) |
| Rebuilding and offline reading | [Build notes](site/README.md) · [中文](docs/index.html) · [English](docs/en/index.html) |

Credit remains with the [upstream projects](https://github.com/ai-materials-institute) and authors. This repository distributes independent analysis, scripts, derived statistics and geometry reconstructed from published tables. Restricted ICSD files, articles, checkpoints and API credentials are excluded. Cite original measurements at source and include the revision and date when citing these analyses, using [CITATION.cff](CITATION.cff).
