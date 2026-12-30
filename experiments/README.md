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
python3 scripts/compare.py local/results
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

## 3. 解释差异 / Interpreting differences

- GP uses `Regressor_4-2odr_all-sym` with four histograms and all eleven symmetry components. It does not repeat the 35,960-model search. The 865 held-out rows are not an untouched prospective test for feature selection.
- Reported coverage uses the predictive distribution with Gaussian observation noise, no truncation and equal-tailed central intervals. The intervals differ from latent-function intervals. A reported 95% instance corresponds to `1.959964` standard deviations on each side.
- Test element sets ignore composition ratios. In the calibration pilot, the 557 sets are split in half by group, not by number of rows. Per-split mean widths and interval scores are summarized by their medians, 10th and 90th percentiles. The 4,000-replicate bootstrap resamples those sets with replacement, retaining their row multiplicities.
- All twelve Pd variants have eight explicit Bi and eight explicit Pb sites. The 20-atom cell is fixed. These are unrelaxed input controls. Individual configurations and strains do not establish real phases or uncertainty bounds.
- A sample's maximum force uses the Euclidean norm per atom. A silicon force difference tests one Cartesian diagonal component. Floating-point kernels, crystallographic tolerances and dependency versions can shift results. The comparison utility reports changes, never writes over the archive.

## 4. 上游缺口 / Known upstream gaps

The [GP-Tc README at the pinned commit](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/README.md#demo) points to `data/Nd0.8Sr0.2NiO2_synth_doped.cif`. The tracked tree contains no such file. Our method uses the published PtPb₃Bi refinement and public featurized data. It cannot establish byte identity with the original screening inputs. No restricted CIFs are redistributed. Full model training, full-corpus literature evaluation, first-principles benchmarks and sample measurements remain outside the completed checks.
