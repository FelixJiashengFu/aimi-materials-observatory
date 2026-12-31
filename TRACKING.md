# 研究跟进记录 / Research log

[检查线上版本](https://felixjiashengfu.github.io/aimi-materials-observatory/tracking.html) · [Check versions online](https://felixjiashengfu.github.io/aimi-materials-observatory/en/tracking.html) · [来源 / Sources](REFERENCES.md)

日期按发布或核查日记录，二者分开。新版本只有在核对方法、单位、输入、样本和正文后才进入已审阅记录。网页按钮和本地命令均按需执行。没有后台计划任务。

The log distinguishes publication dates from review dates. A change in a branch or preprint is a lead for review. Checks run on request. No unattended schedule is active.

## 2026-12-31　跟进 02 / Follow-up 02

**同族排序。** [GP4 与 GP21 的成对对照](reports/zh/benchmark.md) 使用相同的 865 条测试记录。逐行 MAE 下降 0.358 K。GP21 的预测均值排对了 Au、Pd、Rh，但在原高斯观测模型里，实测排序和完全相反的排序分别占 19.13% 与 19.06%。保留了两套权重各自与存档预测的差异。

**混占和力学。** [晶胞排布研究](reports/zh/ordering.md) 把 12 种抽样扩展为 12,870 个固定组成的排布，按母相对称性得到 1,674 个代表。分别固定模型的两个输入块。三套 Nequix 权重各自计算每个代表的单点能和力，再用相同的 14 个起点弛豫。触发 CIF 坐标取整的两次读入按两套解析设置单独记录。对全部 42 个末态另做整体平移，原代码在平移后的位点向量均与最近周期像对照相同。

**材料证据。** [同族测量条件](evidence/family-conditions.json) 补齐了方向、外推方式、比热判据与原文定位。[新快照](evidence/updates-2026-12-31.json) 的 19 项检查均与固定版本一致。将 11 篇 arXiv 论文的基线统一放入资料库，新增对 AutoSuperCon、原胞线性响应、轨道筛选和保形预测综述的检查。未替换原始版本锁。

The [paired comparison](reports/en/benchmark.md) tests the 21-pair checkpoint, two neighbor baselines and the Gaussian joint order of the follow-ups. The [ordering experiment](reports/en/ordering.md) separates input changes from geometry relaxation. Three potentials were evaluated on 1,674 representatives each and all 42 fixed-cell relaxations reached the force criterion. Two CIF parsing warnings are retained for examination. We expanded the check from 15 to 19 sources and kept the [first review](evidence/updates-2026-12-30.json) intact.

## 2026-12-30　跟进 01 / Follow-up 01

在首版之后补入 [独立多晶实验](https://arxiv.org/abs/2604.04653v1)。零电阻 3.08(1) K、磁化 3.01(1) K、比热 2.96(4) K 分别入表，未替换单晶的主比较值。新增 [条件覆盖率评估研究](https://arxiv.org/abs/2611.14521v1) 作为方法对照。下一轮应预先冻结评估分段，并独立报告样本量。两项均按预印本记录。

The three polycrystal criteria span 0.12 K. We retained the original single-crystal endpoint and added a conditional-coverage reference. The [measurement ledger](evidence/criteria.json) separates samples from repeated criteria. The first 13-source comparison was extended to 15 checks.

## 2026-12-30　首轮复核 / First review

| 上游事件 / Event | 证据与影响 / Evidence and consequence |
|---|---|
| 2026-02-24 | AI-MI Nequix 分叉增加示例。The fork includes a CIF interface. The later parent implementation is tracked separately. |
| 2026-05-11 | sci-llm 更新抽取计分。Checked extraction and precedent scorers separately, including a synthetic extra-value case. |
| 2026-07 | PFT 进入 ICML 论文集。Use the [conference tables](https://proceedings.mlr.press/v306/koker26a.html) for the phonon and stability comparison. |
| 2026-08-19 | [Au/Pd/Rh](https://doi.org/10.1021/acs.chemmater.6c01826) 论文在线。These are motif-guided experiments, outside the initial screening list. |
| 2026-09-28 | Graphlet-MP 1.0.0 公开。Matched 149,082 IDs in the manifest. Code compared on `Cleaned`, four commits beyond the dataset README revision. |
| 2026-10-09 | GP-Tc 默认分支最新提交移除一批直方图。The current checkout retains training features and weights, but its README demo CIF is absent. |
| 2026-11-18 | Nequix 上游版本锁定。The JAX calculator and fork helper produce consistent curvature on one silicon component. |
| 2026-12-16 | [GP-Tc 期刊版](https://doi.org/10.1038/s41563-026-02819-9) 发表。The supplementary tables and review file distinguish experimental discovery from subsequent motif exploration. |
| 2026-12-30 | 独立复算，四通道模型与校准。The three follow-ups span 0.106 K in the reconstruction and 1.50 K experimentally. Full 95% coverage is 621/865. |

## 待核实 / Open checks

1. **结构身份 / Identity.** 核查 SrNiO₂ 的具体空间群、相和推理输入。Keep 51.5 K as a prediction. Revisit the Pt–Pb2 multiplicity convention in Table S9.
2. **独立测试 / Validation.** 外层按结构原型和文献日期封存。同一实验的不同版本不得跨集合。Pre-register the temperature-band calibration before validation on new data.
3. **混占 / Disorder.** 已分开检验直方图和对称性，也对有限起点做了弛豫。下一步用更大超胞和局域结构数据检验短程有序。Test larger cells against local structural probes. Do not convert the Ni structural change into a negative label.
4. **文献 / Evidence.** 先抽取 60 条做双人盲核，含明确下限与未知。Track missed negatives, wrong phases, extra values, and missing source spans.
5. **晶格 / Lattice.** 比较固定结构和弛豫结构的 DFT 力与软模，记录超胞、位移和理论设置。A force check alone cannot verify a transition.

## 复核步骤 / Review procedure

Run `python3 scripts/check_updates.py --json` from the repository root. It reads the public organization roster, five repository heads, two dataset records and eleven preprint version histories. Exit 0 means identical, 1 means review needed, 2 means at least one lookup was inconclusive. It leaves the baseline unchanged.

Compare the changed objects to [the pins](evidence/sources.json). Verify paper status against the publisher. Use the [review template](.github/ISSUE_TEMPLATE/evidence.md) to describe what actually changed. Re-run the affected numerical checks, update both languages and add a dated observation above. Document missing inputs and contradictory facts.

只读命令不会改写已有证据。网络异常记为未知。发布新一期时用新旧两组快照做对照，在同一次提交里更新引用、数据、中文、英文与网页。
