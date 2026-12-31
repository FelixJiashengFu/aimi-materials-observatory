# 数据字典 / Evidence guide

[总览](../README.md) · [English](../README.en.md) · [复算 / Reproduce](../experiments/README.md)

## 证据类型 / What each record represents

| 文件 / File | 来源和单位 / Origin and units |
|---|---|
| [criteria.json](criteria.json) | PtPb₃Bi 单晶与多晶。Four reported endpoints from two papers, in K. |
| [family-conditions.json](family-conditions.json) | 实测、外推与条件分列。Published transitions, extrapolated fields, field directions and heat-capacity analysis for Au, Pd, Rh. |
| [gp.json](gp.json) · [classification.json](classification.json) | 第一期复算。Frozen GP4 and probit classifier results, with independent subset checks. |
| [benchmark.json](benchmark.json) | 两套固定回归器和五个对照。Held-out errors, observation intervals, paired resampling, joint posterior and six ranking probabilities. |
| [pd-cell.json](pd-cell.json) | 从表 S1、S2 重建的平均晶胞。Parent coordinates and symmetry permutations. |
| [pd-predictions.json](pd-predictions.json) | 每个排布和对照的模型输出。Compact lookup for both regression means in K and one dimensionless score. |
| [pd-energy.json](pd-energy.json) | 三套权重的相对单点能、力与末态坐标。Relative energies, maximum force norms and relaxed fractional coordinates. |
| [pd-summary.json](pd-summary.json) | 从上述三份表独立汇总。Recomputed with the Python standard library by [pd_summary.py](../experiments/pd_summary.py). |
| [ptpb3bi.json](ptpb3bi.json) · [graphlets.json](graphlets.json) · [zenodo.json](zenodo.json) | 首个 Pt 周围的几何、八种输入与清单核对。Geometry, descriptor tests and manifest audit. |
| [scoring.json](scoring.json) · [nequix.json](nequix.json) · [nequix-parent.json](nequix-parent.json) · [forces.json](forces.json) | 合成评分、Si 曲率和 Pt 单点。Designed scorer cases, silicon curvature and one Pt compound. |
| [library.json](library.json) · [sources.json](sources.json) · [本次核查](updates-2026-12-31.json) | 资料、源代码与只读核查日期。Bibliography, exact source revisions and the latest on-demand comparison. |

## 如何解读排布编号 / Reading an ordering ID

晶胞是三维周期结构。a=b=11.4966 Å，c=4.09250 Å，夹角均为 90°。坐标按 a、b、c 的分数表示，未指定氧化态。数组索引 0–15 是混占位点，16–19 固定为 Pd。网页把索引显示为 1–20。十六位整数的最低位对应网页位点 1，1 表示 Bi，0 表示 Pb。必须恰有八位为 1。网页编号 `00FF` 对应十进制 255，位点 1–8 为 Bi。编号不改变精修晶格。

The original mixed cell has 0.5 Pb and 0.5 Bi on each of the first 16 sites. An ordered assignment replaces every such site with one whole atom. Bit i of the integer mask is one for Bi at zero-based index i. Four-digit IDs on the website use hexadecimal. The first bit is the least significant. Only masks with eight set bits are valid. The mixed row has its own profile and does not count among the 12,870 assignments.

Each permutation maps old site i to new site p[i]. The smallest integer in an orbit is its representative. A representative carries multiplicity 1, 2, 4 or 8. The assignment-weighted distribution counts each mask once. The orbit-weighted view takes one canonical member per orbit. Neither is a thermal distribution. Files from external crystallographic databases are not redistributed.

## 从编号读出预测 / From mask to prediction

`representatives` 存放 [代表编号, 特征组合编号]。先用母相的位点置换找到对应代表，再检查 `exceptions` 是否为该排布单列了结果。`profiles` 前三列对应 10⁻⁵、10⁻³、10⁻² Å 三种容差下的空间群号。后九列的顺序由 `layout` 给出。每个模型依次更新两类特征、只更新直方图、只更新对称性。未更新的量使用平均混占参考值。

The following example works from the repository root with Python 3.11+ and no scientific packages. It reads the full-precision values used by the viewer. Separate input IDs are assigned per model, so comparing numeric IDs across models has no meaning.

```python
import sys
sys.path.insert(0, "experiments")
from pd_summary import tables

cell, gp, energy, orbits, by_mask = tables()
mask = int("00FF", 16)
profile = gp["profiles"][by_mask[mask]]
for model in ("gp4", "gp21", "classifier"):
    column = gp["layout"].index(model + "_both")
    query = profile[column]
    print(model, gp["models"][model]["predictions"][query])
```

The `input_ids` array pairs a histogram ID and a site-vector ID. Within each block, 0 denotes the reference. IDs identify equal arrays before rounding any predictions. The stored classification cutoff is inclusive. The two artificial combinations diagnose feature sensitivity. They need not correspond to a realizable structure. The fixed-cell energy always uses the real explicit assignment specified by the mask.

## 能量和弛豫 / Energy and relaxation

`pd-energy.json` 的 `columns` 定义了 `rows`。每种权重各自减去该权重下最低的固定晶胞单点能，单位 meV/原子。力为一个晶胞中最大的三维原子力范数，单位 eV/Å。弛豫的能量变化为末态减初态，单位仍为 meV/原子。弛豫结果按权重名称和试验次序与 `relaxed_profiles` 对应。用 `roundtrip` 单独检查 CIF 默认取整和保留分数坐标的差异。

Rows in the fixed-cell table are symmetry representatives. The viewer reuses their model energies for symmetry mates. The 12 seeded draws and two symmetry-preserving controls form a separate relaxation panel for each of three potentials. The reference coordinates in `pd-cell.json` remain unchanged. The numerical force criterion alone establishes neither a stable phase nor a superconducting transition.

## 周期边界对照 / Periodic boundary control

弛豫后的主路径使用原来的位点匹配方式。另存的 `periodic_profiles` 只换掉坐标比较，直方图不变。`boundary_audit.rows` 逐项记录原输出、最近周期像的向量、平移后由上游代码输出的向量，以及原方法未识别的位点与对称操作匹配数。这个数按“位点和操作”组合计数，不能直接当作空间群的操作数。

The original and nearest-image queries share identical post-relaxation histogram inputs. For an independent check we translate all atoms by (0.137, 0.183, 0.231) in fractional coordinates, export a new CIF and call the upstream site extractor. `missed_operations` counts site–operation pairs. This audit changes no training arrays. The two CIF idealization checks are a separate comparison at the original origin.

## 温度对照 / Temperature benchmark

`low4` 和 `high4` 按 GP4 的预测划分，`low21` 和 `high21` 按 GP21 划分。边界为 10 K，恰好 10 K 归入低温组。每个分组内所有模型都在相同的记录上比较。全体记录均来自原论文使用的历史数据，分组不构成独立外部验证。

The two Gaussian models supply central observation intervals. `score_K` includes both full width and miss penalties. `macro_mae_K` equally weights element sets after averaging within each. `paired_21_minus_4` uses differences of absolute errors in K. A negative value favors GP21. `contrasts` stores covariance in K², pairwise probabilities and all permutations separately for latent and noisy observation distributions. Rank probabilities are model-implied and have not been calibrated against independent families.
