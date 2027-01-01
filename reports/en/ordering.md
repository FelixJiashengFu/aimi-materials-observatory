# Site ordering | Can the model see a two-atom swap?

[中文](../zh/ordering.md) · **English** · [Swap Pb and Bi](https://felixjiashengfu.github.io/aimi-materials-observatory/en/ordering.html) · [Overview](../../README.en.md) · [Reproduce](../../experiments/README.md)

> The refinement of PdPb₂Bi₂ supplies average occupancies. With eight Pb and eight Bi on 16 sites at fixed coordinates, there are **12,870 assignments**. They form 1,674 symmetry-distinct orbits. Even taking both regression inputs and the classifier input together leaves only 222 distinct input combinations among the representatives. A matched pair illustrates the lost information.

## 01 What did the crystallography resolve?

[Verbitsky et al.](https://doi.org/10.1021/acs.chemmater.6c01826) report a 4.2 K superconducting transition for the Pd compound. As explained on [p. 7 and in Tables S1 and S2 of the preprint](https://arxiv.org/abs/2606.26258v1), Pb and Bi have similar X-ray scattering factors. Laboratory single-crystal diffraction could not resolve their individual occupancies. The refinement constrains the mixed sites to equal fractions using the ICP composition. Local order, vacancies and larger-scale composition fluctuations remain unresolved.

In the average structure each mixed site contributes an equal blend of Pb and Bi properties. In an explicit arrangement each site carries a single species. Even the absolute difference can change. Two identical mixed sites have zero difference after averaging. Giving them different elements creates a nonzero difference whenever those elements have different property values. The order of operations matters.

$$
|\mathbb E X-\mathbb E Y|\leq\mathbb E|X-Y|.
$$

We fix the tetragonal lattice at a=b=11.4966 Å and c=4.09250 Å, use three-dimensional periodic boundaries and start in P4₂/mnm (136). The model uses fractional coordinates without oxidation-state decoration. Four Pd atoms stay fixed while eight Pb and eight Bi occupy the remaining sites. Each pattern repeats in every periodic image. This is a finite-cell input experiment.

## 02 From 12,870 assignments to 1,674 representatives

The [cell record](../../evidence/pd-cell.json) preserves the site order. The two layers at z=0 and z=½ are viewed along c, with a to the right and b up. Site numbering starts at 1 in the viewer. The least significant bit of the hexadecimal ID refers to site 1. A set bit means Bi. Thus 00FF puts Bi on the first eight sites and FF00 on the other eight. Both retain parent symmetry with different species distributions.

The [enumeration](../../experiments/pd_cell.py) uses [pymatgen](https://doi.org/10.1016/j.commatsci.2012.10.028) and [spglib](https://doi.org/10.1080/27660400.2024.2384822) to map sites under periodic boundary conditions. Of the 16 space-group operations in the parent cell, several act identically because every site has z=0 or ½. Eight distinct permutations remain. An orbit contains the assignments related by these permutations. Exchanging Pb and Bi labels alone is not an added symmetry.

| Assignments per orbit | Orbits | Assignments |
|---:|---:|---:|
| 1 | 2 | 2 |
| 2 | 10 | 20 |
| 4 | 112 | 448 |
| 8 | 1,550 | 12,400 |
| Total | 1,674 | 12,870 |

Averaging the number of assignments fixed by each permutation gives an independent count.

$$
N=\binom{16}{8}=12870,\qquad
N_{\mathrm{orbit}}=\frac{12870+150+70+6+6+70+150+70}{8}=1674.
$$

We permute sites only in this cell. See [Hart and Forcade](https://doi.org/10.1103/PhysRevB.77.224115) for a broader treatment of derivative structures. Across tolerances of 10⁻⁵, 10⁻³ and 10⁻² Å at a fixed angular tolerance of 5°, no fixed assignments changed group number. The models use the first tolerance. We [computed features for every assignment](../../experiments/orderings.py) before comparing orbit mates. The number of assignments whose feature profile differed from their representative was 0.

## 03 Hold histograms or symmetry fixed

Let H₀ and S₀ denote the mixed-site pair histograms and symmetry vector, and Hᵢ and Sᵢ their ordered counterparts. We freeze both regressors and the classifier. Each assignment has equal weight here. The temperature columns show minimum, median and maximum. The classifier column counts scores at or above 0.750.

| Input | GP4 / K | GP21 / K | Passing scores |
|---|---:|---:|---:|
| Mixed reference H₀,S₀ | 2.8476 | 3.2092 | Score 0.7548 |
| Histograms only Hᵢ,S₀ | 2.8991 / 2.9564 / 3.0221 | 3.1161 / 3.1405 / 3.1571 | 12,786 |
| Symmetry only H₀,Sᵢ | 2.5009 / 2.5009 / 3.3785 | 2.0793 / 2.0793 / 3.5003 | 286 |
| Both Hᵢ,Sᵢ | 2.8349 / 3.1583 / 3.4098 | 2.4512 / 2.5229 / 3.3910 | 5,898 |

With the histograms already updated, restoring the symmetry of each assignment changes the threshold decision on **6,896** assignments. Counting one representative per orbit gives 791 / 1,674 passing scores with both inputs updated. Seven of the original 12 draws passed. Each of the 12 earlier results was checked individually.

Holding one block fixed creates inputs that may have no physical realization. A four-term difference measures departure from additivity.

$$
I_i=f(H_i,S_i)-f(H_i,S_0)-f(H_0,S_i)+f(H_0,S_0).
$$

The mean absolute interaction is 0.54032 K for GP4 and 0.50205 K for GP21. It measures how these input changes combine inside each model. The score cutoff does not specify a thermal population, and the span of the means cannot serve as experimental error bars. [Inputs and outputs](../../evidence/pd-predictions.json) · [Statistics](../../evidence/pd-summary.json)

## 04 Two distinct cells with identical GP inputs

<picture><source media="(prefers-color-scheme: dark)" srcset="../../docs/assets/ordering-dark.svg"><img src="../../docs/assets/ordering.svg" alt="Two arrangements with matching regression and classification inputs, shown layer by layer" width="960"></picture>

Among orbit representatives with identical input arrays for both regressors and the classifier, we selected the pair with the largest MP‑1 single-point energy difference. A is **5369** and B is **4D99**. Both give 3.0980 K with GP4, 3.3829 K with GP21 and 0.7610 for classification. We compared the inputs on the two bin grids and the site vectors before prediction. Display rounding plays no role in the match.

For B minus A, the energy differences from MP‑1, PFT and PFT without co-training are **+11.547, +10.837, +9.719 meV/atom**, respectively. The potentials can respond to structural differences that these GP features discard. We deliberately selected an extreme contrast. It provides no estimate of frequency and cannot determine the low-temperature structure.

## 05 Where the potentials disagree

The [AI‑MI Nequix fork](https://github.com/ai-materials-institute/nequix/tree/e997361234f7707e316904057fa1f77a36d2a4fa) and [ASE](https://doi.org/10.1088/1361-648X/aa680e) provide single-point results on 1,674 representatives. We subtract the lowest fixed-cell energy separately within each checkpoint. We also checked 16 pairs of symmetry mates per checkpoint. The largest energy discrepancy was 0.000763 meV/atom. Each row compares structures evaluated under one set of weights.

| Checkpoint | Minimum ID | Energy span / meV per atom | Median change after 14 relaxations / meV per atom | Cutoff crossings |
|---|---|---:|---:|---:|
| MP‑1 | 11AF | 22.169 | −4.939 | 1 |
| MP‑1 PFT | 1E96 | 18.767 | −4.818 | 0 |
| PFT without co-training | 11AF | 25.278 | −2.968 | 0 |

Giving each orbit equal weight, the Spearman correlation of MP‑1 and PFT energy ranks is 0.799. Under PFT, 11AF lies 0.714 meV/atom above its minimum. Under MP‑1, 1E96 lies 0.463 meV/atom above its minimum. Differences this small need an independent reference. The three models share their ancestry.

Relaxations start from the 12 draws with seed 20261230 plus 00FF and FF00. Each checkpoint runs BFGS with fixed lattice vectors, a maximum step of 0.10 Å and at most 120 steps. All 42 runs reached a maximum force below 0.015 eV/Å. The largest displacement of any atom was 0.1501 Å. This stopping rule does not test phonon stability, finite-temperature effects or competing phases. [Energy and force records](../../evidence/pd-energy.json)

## 06 A rounding shift below a thousandth of an angstrom

E741 and 68C7 relaxed with PFT without co-training triggered CIF read-back warnings. The default parser idealized a coordinate near 2/3. We compared both reads with `frac_tolerance=0`, which suppresses that idealization. The main results preserve the relaxed coordinates.

| ID | Maximum shift / Å | Space group, preserved → default | GP4 / K, preserved → default | GP21 / K, same order |
|---|---:|---|---|---|
| E741 | 0.000495 | 38 → 6 | 3.1992 → 3.2040 | 3.7270 → 4.0991 |
| 68C7 | 0.000323 | 6 → 6 | 3.1449 → 3.1449 | 4.2313 → 4.2313 |

For E741 the pair histograms agree but the site-symmetry vector changes. At 10⁻³ Å both paths give group 38. This difference reflects parsing and tolerance choices. It provides no evidence of a phase transition. For 68C7 both feature blocks remain identical. [Read-back procedure](../../experiments/orderings.py) · [Input IDs](../../evidence/README.md)

## 07 Shift the origin without changing the geometry

All 42 relaxations preserve the space-group number, yet all 42 change the site vector under the original comparison. For B58A after MP‑1 relaxation, a symmetry operation maps a site's fractional height from 0.99999998 to about 0.00000002. The separation across the boundary is about 4×10⁻⁸ in fractional units. Direct subtraction gives nearly one.

The [upstream extractor](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/SplitGraphletSymmetryProcessor.py#L218-L237) takes both fractional coordinates modulo one before comparing them component by component. In the [independent control](../../experiments/pd_predict.py) we hold relaxed geometry and histograms fixed and compare the nearest periodic images. For two fractional coordinates x and x′, apply the following operation component by component.

$$
d=x'-x,\qquad d_{\mathrm{per}}=d-\operatorname{round}(d).
$$

As an independent check, translate every atom in each relaxed cell by the same fractional vector (0.137, 0.183, 0.231), write a new CIF and run the unchanged upstream symmetry extractor. It agrees with the nearest-image control on all 42 vectors. This experiment changes only the symmetry block at query time. Training inputs and weights remain fixed.

| Potential used for geometry | Original GP21 shift / K | Nearest-image GP21 shift / K | Changed site vectors, original → control |
|---|---:|---:|---:|
| MP‑1 | 1.52397 | 0.00126 | 14 → 0 |
| MP‑1 PFT | 1.56897 | 0.00200 | 14 → 0 |
| PFT without co-training | 1.64857 | 0.00119 | 14 → 0 |

Each shift is the median absolute change in predicted mean across 14 starting cells. For B58A, GP21 moves from 2.5440 K to 3.8955 K after MP‑1 relaxation. With nearest-image comparison it moves to 2.5446 K. The original change cannot be attributed solely to bond lengths or lattice physics. We retain both results. The training set has not been regenerated, and the test does not show that one path will be more accurate on new materials.

## 08 What to test next

Compare energy differences and forces for A, B, 11AF and 1E96 with consistent relativistic settings and convergence criteria in a first-principles calculation. Then test larger cells and variable composition. If ranks are unstable, keep competing structures. Resolving short-range order still requires diffraction or local probes. The [family comparison](benchmark.md) tests the separate question of temperature ranking.
