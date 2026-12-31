# 复现实验 / Reproduce the analyses

[中文](../README.md) · [English](../README.en.md) · [版本 / Pins](../evidence/sources.json) · [原始输出 / Results](../evidence/)

本库在 Apple Silicon 的 CPU 上运行，Python 3.11.18。公开仓库的整个运行环境与本实验选用的函数存在差别。例如 sci-llm 完整项目要求 Python 3.13，这里只运行独立 CSV 评分函数和引文辅助函数。没有请求在线模型、启动 MCP 服务、下载完整 ICSD 或训练权重。

The runs used Apple Silicon CPU and CPython 3.11.18. The environments below cover the audited functions. The complete sci-llm package specifies Python 3.13. Here only its standalone CSV scorer and citation helper were imported. No live model calls, MCP service, full ICSD download or retraining is required.

## 1. 准备输入 / Public inputs

Run commands from the repository root. Git, Python, uv and network access are needed for setup. Allow several GB for the isolated environments, source trees and temporary matrices. Do not commit `local/`. The two numerical environments deliberately separate NumPy 2 and NumPy 1 dependencies.

```bash
python3 scripts/get_inputs.py
uv venv --python 3.11 local/graph-env
uv venv --python 3.11 local/jax-env
uv pip install --python local/graph-env/bin/python -r experiments/requirements-graph.txt
uv pip install --python local/jax-env/bin/python -r experiments/requirements-jax.txt
mkdir -p local/results
export JAX_PLATFORMS=cpu OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
```

`get_inputs.py` fetches five Git commits, the Zenodo manifest and the HF full property split. The source trees include GP weights, feature archives and Nequix checkpoints. Each experiment checks the relevant Git revision. GP array readers use literal byte blocks from pinned files without executing pickle opcodes. A different file layout requires review. The three Nequix checkpoints come from the AI‑MI fork for both runs.

## 2. 逐项复算 / Run the tests separately

```bash
G=local/graph-env/bin/python
N=local/jax-env/bin/python
$G experiments/manifest.py local/manifest.tsv > local/results/zenodo.json
$G experiments/scoring.py local local/supercon.parquet > local/results/scoring.json
$G experiments/crystals.py local > local/results/graphlets.json
$G experiments/structure.py > local/results/ptpb3bi.json
$G experiments/posterior.py local > local/results/gp.json
$G experiments/classifier.py local > local/results/classification.json
$N experiments/curvature.py local nequix > local/results/nequix.json
$N experiments/curvature.py local nequix-parent > local/results/nequix-parent.json
$N experiments/forces.py local > local/results/forces.json
python3 scripts/compare.py local/results --only zenodo scoring graphlets ptpb3bi gp classification nequix nequix-parent forces
```

The force test reads the canonical geometry under `evidence/` by default. Compare the regenerated geometry before interpreting new force results. The GP and classifier each construct their own features from the published coordinates, including the twelve ordered Pd controls.

| 脚本 / Script | 数据与验证 / Evidence and test |
|---|---|
| [manifest.py](manifest.py) | 逐个匹配清单中的 mp-ID。Compare the manifest checksum, file syntax, counts and unmatched IDs. |
| [scoring.py](scoring.py) | 统计非空字段，执行八个合成用例。Check full-split SHA, 1,329 refs and expected score vector. |
| [crystals.py](crystals.py) | 8 份几何，10/20/40 箱。Check invariance and compare transport, CDF and kernel implementations. |
| [structure.py](structure.py) | 表 S6、S7、S9 与家族论文 S1、S2。Check 20 sites, group 136, volume and nine periodic contacts. |
| [posterior.py](posterior.py) · [check_gp.py](check_gp.py) | 4,325 条固定回归数据。Recover constant, covariance, noise and training scaler. Check the original model on 96+24 rows. |
| [calibration.py](calibration.py) | 重复 100 次按元素集合拆分，另做 4,000 次分组自助法。Seed 20261230. The 10 K boundary is exploratory. |
| [classifier.py](classifier.py) · [check_class.py](check_class.py) | 末两条不入拆分。Independent unwhitened variational probit posterior. A small cross-check uses 64 inducing points and 20 queries. |
| [curvature.py](curvature.py) · [forces.py](forces.py) | CPU 双路径求导与刚体平移。Use the full precision JSON values for comparisons. |

## 3. 第二期复算 / Reproduce the second study

第一期的环境和输入可以直接复用。新计算只需要锁定的 GP‑Tc 和 AI‑MI Nequix 两棵代码树。网站和数据表本身可以脱网阅读。先运行总核查，再按需重新做计算。原晶胞枚举需要逐一生成并回读 12,870 份临时 CIF，耗时明显长于查看已发布的结果。

Use the same two environments. The paired benchmark runs independently of the occupancy study. Check the parent geometry first. The graph environment writes only numeric arrays to a temporary archive, which stays outside version control. Set `--workers 1` to reduce CPU usage. The archive command refuses to overwrite an existing file.

```bash
python3 scripts/verify.py
$G experiments/test_controls.py -v
$G experiments/benchmark.py local > local/results/benchmark.json
$G experiments/pd_cell.py > local/results/pd-cell.json
python3 scripts/compare.py local/results --only pd-cell benchmark
$G experiments/orderings.py local local/pd.npz --workers 2
$N experiments/pd_energy.py local > local/results/pd-energy.json
$G experiments/pd_predict.py local local/pd.npz local/results/pd-energy.json > local/results/pd-predictions.json
python3 experiments/pd_summary.py local/results > local/results/pd-summary.json
python3 scripts/compare.py local/results --only pd-cell pd-energy pd-predictions pd-summary
```

| 计算 / Computation | 实际检查 / Checks |
|---|---|
| [regression.py](regression.py) · [benchmark.py](benchmark.py) | 4 与 21 个二阶通道的完整后验。Two frozen fits, label-aligned test arrays, composition and learned-kernel neighbors, six rankings from bivariate contrast integrals, 4,000 paired group resamples. |
| [pd_cell.py](pd_cell.py) | 在周期坐标中确认置换闭合性。Count orbits by direct partition and independently by counting fixed assignments. |
| [orderings.py](orderings.py) | 固定坐标，逐个处理每种 8∶8 排布。Re-read the transient CIF, verify sites, compare symmetry at three tolerances and compute the 21 pair histograms on each checkpoint's own bin grid. |
| [pd_energy.py](pd_energy.py) | 3 × 1,674 次代表构型单点和 3 × 14 次弛豫。Compare symmetry mates, force balance, checkpoint-specific relative energies and fixed-cell BFGS relaxation. |
| [pd_predict.py](pd_predict.py) | 分别固定直方图或对称性。Deduplicate only identical inputs, score the two artificial controls, compare CIF parsing paths and nearest-image matching against translated cells, recover all 12 original draws and the reference. |
| [pd_summary.py](pd_summary.py) | 无需科学计算环境即可复核。Summarize all assignments from the committed records with `python3 experiments/pd_summary.py`. |

**来源与约定。** [表 S1、S2](https://arxiv.org/abs/2606.26258v1) 给出平均晶胞与混占比例。空间群分析使用 spglib 2.6.0 和 pymatgen 2025.10.7，`symprec` 依次为 0.00001、0.001、0.01 Å，角容差均为 5°。模型沿用第一个值。位点向量的运算保留上游 `np.allclose` 判定。输出坐标是周期分数坐标。固定晶胞 BFGS 每步最大位移 0.10 Å，最多 120 步，以最大力小于 0.015 eV/Å 为停止条件。重算时检查 CIF 的取整警告和位点对应关系。

**Interpreting reruns.** The archived energy panel uses the MP‑1, MP‑1 PFT and MP‑1 PFT without co-training weights in that order. The predictor reads the canonical cell only after the regeneration check. Floating-point changes can alter convergence steps, ties, symmetry or bin assignments. The comparison reports these changes for review. Check [the data dictionary](../evidence/README.md) before interpreting IDs. Read the [rank study](../reports/en/benchmark.md) and [ordering study](../reports/en/ordering.md) for limits.

**Software and procedure.** [pymatgen](https://doi.org/10.1016/j.commatsci.2012.10.028), [spglib](https://doi.org/10.1080/27660400.2024.2384822) and [ASE](https://doi.org/10.1088/1361-648X/aa680e) supply structure, symmetry and optimization routines. The CIF round-trip and tolerance checks also drew on the pymatgen workflow in [Kassis et al., Scientific Agent Skills](https://arxiv.org/abs/2609.00065). The inputs, measurements and all statistical comparisons are documented separately.

## 4. 解释差异 / Interpreting differences

- The first GP study uses `Regressor_4-2odr_all-sym` with four histograms and all eleven symmetry components. It does not repeat the 35,960-model search. The 865 held-out rows are not an untouched prospective test for feature selection.
- Reported coverage uses the predictive distribution with Gaussian observation noise, no truncation and equal-tailed central intervals. The intervals differ from latent-function intervals. A reported 95% instance corresponds to `1.959964` standard deviations on each side.
- Test element sets ignore composition ratios. In the calibration pilot, the 557 sets are split in half by group, not by number of rows. Per-split mean widths and interval scores are summarized by their medians, 10th and 90th percentiles. The 4,000-replicate bootstrap resamples those sets with replacement, retaining their row multiplicities.
- All twelve original Pd variants have eight explicit Bi and eight explicit Pb sites. The 20-atom cell is fixed. These are unrelaxed input controls. Individual configurations and strains do not establish real phases or uncertainty bounds.
- A sample's maximum force uses the Euclidean norm per atom. A silicon force difference tests one Cartesian diagonal component. Floating-point kernels, crystallographic tolerances and dependency versions can shift results. The comparison utility reports changes, never writes over the archive.

## 5. 上游缺口 / Known upstream gaps

The [GP-Tc README at the pinned commit](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/README.md#demo) points to `data/Nd0.8Sr0.2NiO2_synth_doped.cif`. The tracked tree contains no such file. Our method uses the published PtPb₃Bi refinement and public featurized data. It cannot establish byte identity with the original screening inputs. No restricted CIFs are redistributed. Full model training, full-corpus literature evaluation, first-principles benchmarks and sample measurements remain outside the completed checks.
