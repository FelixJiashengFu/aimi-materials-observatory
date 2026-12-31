# GraphletDatabase | Comparing local environments in crystals

[简体中文](../zh/graphlet-database.md) · **English** · [Interactive report](https://felixjiashengfu.github.io/aimi-materials-observatory/en/graphlet-database.html) · [Overview](../../README.en.md)

> Two histograms labelled “bond length” may encode different quantities. Check neighbor selection, multiplicity, centers and channel order first. We generated tensors from eight CIF inputs, selected four channels by name and evaluated the same kernel with two codebases.

## 01 Why retain a distribution?

Consider a fictitious material with half its bonds at 2 Å and half at 4 Å. A second one has only 3 Å bonds. Both have mean length 3 Å. Moving the first distribution onto the second shifts half a unit of mass by 1 Å in each direction, at a total cost of 1 Å. Preserving distributions retains this distinction.

[Panigrahi et al.](https://arxiv.org/abs/2606.10195v1) develop the representation for inorganic crystals. [GraphletDatabase](https://github.com/ai-materials-institute/GraphletDatabase/tree/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623) converts CIFs to local descriptors and distances. [Graphlet‑MP](https://doi.org/10.5281/zenodo.20532978) supplies precomputed descriptors for calculated Materials Project structures. Experimental structures, occupancies and measurement conditions need their own provenance.

## 02 From one CIF to 79 channels

The [constructor](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_core.py#L888-L925) reads a structure with pymatgen, reduces it to a primitive cell, enumerates sites, neighboring pairs and centers with two neighbors, then attaches elemental attributes with multiplicities. Neighbors can be periodic images.

The [neighbor filter](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlets.py#L207-L248) keeps Voronoi weights of at least 0.01 and distances below 1.5 times the sum of site radii. After the weight filter, a contact shorter than 1 Å raises an exception. Radii tables, site occupancy and cutoffs affect the graph. A small deformation close to a threshold can change its edge count.

| Order | Object | Statistics | Count |
|---|---|---|---:|
| First | Site | Ten elemental attributes | 10 |
| Second | Neighbor pair | Mean and absolute difference per attribute, plus distance | 2 × 10 + 1 = 21 |
| Third | Center and two neighbors | Mean, SD, skewness and kurtosis of each attribute, the three lengths and the three angles | 4 × (10 + 2) = 48 |

There are 79 channels. A center with d neighbors contributes d(d−1)/2 pairs of neighbors. Four neighbors give six combinations. Reducing a degree of 12 to 11 reduces 66 combinations to 55. Only the two edges incident to the center are required.

The [grouping key](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlets.py#L439-L469) rounds the central distances to 0.1 Å and apex angle to 10°. That controls multiplicity grouping. Subsequent histogram discretization uses centers derived from the reference set. Rounding precision and final bin width are distinct.

## 03 Two redundancies worth deriving

The mean interior angle of a nondegenerate triangle is 60°. The mean-angle channel alone carries little shape information. Angle SD can still distinguish 60°, 60°, 60° from 30°, 60°, 90°. Examine definitions and variance before interpreting a length scale.

For kurtosis, center three values at their mean, obtaining a, b and c with a+b+c=0. Substitution of c=−a−b gives

$$
a^4+b^4+c^4=\tfrac12(a^2+b^2+c^2)^2,\qquad
\frac{m_4}{m_2^2}-3=-1.5.
$$

Here the central moments use divisor three and the variance is positive. The [implementation](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlets.py#L613-L647) uses SciPy's default excess kurtosis for SD above 10⁻⁶ and returns zero otherwise. For one triplet, this largely flags near-constant versus varying entries. The proportions of both kinds of triplets in a crystal may still carry information. A count of 79 channels does not establish 79 independent signals.

## 04 Shared grids and one-dimensional transport

The [reference builder](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_core.py#L1062-L1136) aggregates values and counts, sorts feature names and defaults to 20 bins. The [encoder](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_core.py#L1257-L1336) assigns values to the nearest center. Track edge-bin occupancy when new inputs extend beyond the reference range. Distinct outliers may land in the same terminal bin and become indistinguishable.

The shape is materials × channels × bins × 2. The last axis stores center and height. Remove padding and normalize each nonempty channel to unit mass. On a common increasing grid x the one-dimensional Wasserstein distance follows from the cumulative masses.

$$
W_1(p,q)=\sum_{i=1}^{B-1}(x_{i+1}-x_i)\left|\sum_{j=1}^{i}(p_j-q_j)\right|.
$$

Take centers 0, 1, 2 with p=(1/2,1/2,0) and q=(0,1/2,1/2). The cumulative difference over each interval is 1/2, giving distance 1. Doubling the spacing gives physical distance 2. Dividing by the width restores one bin of transport. Matching shapes do not imply matching units.

The paper defines a comparison normalized by bin width. In [pairwise_material_emd_vectors](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_emd.py#L579-L613), `bin_widths` is optional. Below we use individual distances in the original coordinates. Aggregation across physical units requires explicit scales. GP‑Tc further standardizes centers with training statistics.

## 05 Where the numbers 79, 67 and 4 come from

The [GP‑Tc feature map](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/FEATURE_INDEX_MAPPING.md) lists 10+21+36=67 histogram features. Third order retains mean, standard deviation and kurtosis. Comparing names with the 79 channels here leaves precisely 12 additional third-order skewness channels. The 11 site-symmetry features live separately. Each prediction task selects a subset.

| Regression feature | GP‑Tc index | Index in this 79-channel run | Result of reusing the old index |
|---|---:|---:|---|
| `EA_abs_2_ord` | 13 | 15 | `Column_std_3_ord` |
| `AtomicWeight_mean_2_ord` | 18 | 3 | `EA_mean_3_ord` |
| `Column_mean_2_ord` | 26 | 10 | `IP_skew_3_ord` |
| `bond_len_2_ord` | 30 | 74 | `NValence_kurt_3_ord` |

Indices are zero-based and read from `hist_names`. Resolve names again after changing the reference set. Production inference also requires the intended elemental table, neighbor rules, separate classifier and regressor grids, training scaler and symmetry features. We isolate the histogram kernel below.

## 06 Eight inputs and three implementations

The [experiment](../../experiments/crystals.py) generates diamond Si and Ge and rocksalt NaCl and MgO with lattice constants 5.43, 5.66, 5.64 and 4.21 Å. These four define the reference bins. Additional geometry controls translate Si, double one lattice vector in a supercell, or set its lattice constant to 5.45 and 5.65 Å. See the [output matrix](../../evidence/graphlets.json).

| Relative to Si | Channels with W₁ above 10⁻⁷ | Pair-length W₁ / Å | Four-channel kernel |
|---|---:|---:|---:|
| Original, translated, doubled | 0 each | 0 | 2.5000 |
| Si at 5.45 Å | 1 | 0 | 2.5000 |
| Si at 5.65 Å | 3 | 0.06272 | 2.3336 |
| Ge | 22 | 0.06272 | 1.8399 |
| NaCl | 68 | 0.43904 | 0.6502 |
| MgO | 59 | 0.25088 | 0.7779 |

The tensor has shape 8 × 79 × 20 × 2. Our CDF sum agreed with the [POT calculation](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_emd.py#L281-L368) to within 7.11 × 10⁻¹⁵ across 5,056 ordered pair-channel entries. Using the four channels above, weights (1, 0.5, 0.25, 0.75), scales (1, 10, 5, 0.25) and no symmetry term, the [database kernel](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_emd.py#L657-L721) and [GP‑Tc implementation](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/sc_train_gp-main/kernels/new_sg_featurization_sg_emd_kernel.py#L144-L184) agreed to 2.22 × 10⁻¹⁶ on the 8 × 8 matrix. Its diagonal is the weight sum, 2.5.

The 5.45 Å example shows an actual deformation invisible to the selected channels. Discretization and feature selection both suppress information. This check does not establish end-to-end interchangeability on arbitrary CIFs.

## 07 From the release to the next test

The [data notes](https://zenodo.org/records/20532978/files/README_DATASET.md?download=1) start with 154,879 CIFs. Short contacts account for 5,621 failures, missing attributes for 170 and absent neighbors for two. Removing those 5,793 failures and four legacy identifiers yields 149,082 entries. The deposit identifies `2d5d8e1` as the generation revision. Our snapshot is four commits later at `53a0e72` on `Cleaned`.

We parsed the [Zenodo manifest](https://zenodo.org/records/20532978/files/MANIFEST.tsv?download=1), checked positive sizes, checksum syntax and identifiers, and matched 149,082 graphlet files to 149,082 histograms with zero unmatched IDs, plus three shared files. The [audit](../../evidence/zenodo.json) concerns the listing. It does not validate the bytes of every archived object or their physical accuracy.

With 10, 20 and 40 bins on the same reference set, the pair-length W₁ for Si at 5.65 Å was 0.12544, 0.06272 and 0.09408 Å respectively. This channel had no edge-bin counts across the eight structures. The 5.45 Å example remained at zero for all three resolutions. A broader study should examine neighbor-rank stability. For the [PtPb₃Bi geometry check](../../evidence/ptpb3bi.json), distinguish radial enumeration at 3.10 Å from the Voronoi filter. See the [reproduction guide](../../experiments/README.md).

## 08 Two distinct tests of equivalence

The [PdPb₂Bi₂ experiment](ordering.md) first maps sites under the parent space group and then compares histograms and site features for each assignment. The first test asks whether an operation superimposes the labels. The second asks whether finite input arrays agree entry by entry. Distinct arrangements can collapse to the same representation.

The [upstream pair routine](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/PYGraphlets.py#L278-L326) groups contacts by element pair and distance rounded to one decimal place, then bins a retained distance on a fixed grid. The kernel sees these summaries. We retain that implementation and compare individual inputs before assuming that symmetry mates have identical features.
