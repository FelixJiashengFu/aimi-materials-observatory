# 晶格与证据｜从一条超导预测到一个结构家族

**中文** · [English](README.en.md) · [打开双语研究站](https://felixjiashengfu.github.io/aimi-materials-observatory/) · [查看更新记录](TRACKING.md) · [复算实验](experiments/README.md) · [证据与引用](REFERENCES.md)

[![晶格与证据。PtPb₃Bi 的论文预测 2.93 K、样品实测 2.98 K 与公开权重回算 2.934 K，右侧是 Pt 周围的九个近邻](docs/assets/cover-zh.svg)](https://felixjiashengfu.github.io/aimi-materials-observatory/)

<a href="https://felixjiashengfu.github.io/aimi-materials-observatory/"><img src=".github/site-zh.svg" width="132" height="36" alt="打开研究站"></a> <a href="https://felixjiashengfu.github.io/aimi-materials-observatory/ordering.html"><img src=".github/lab-zh.svg" width="146" height="36" alt="动手交换原子"></a> <a href="https://github.com/FelixJiashengFu/aimi-materials-observatory#start-of-content" title="打开仓库后，点击右上角的 Star"><img src=".github/star-zh.svg" width="182" height="36" alt="在 GitHub 点星 · aimi-materials-observatory"></a>

**第二期 · 2026 年 12 月 31 日。** 一个模型把 PtPb₃Bi 的超导转变温度预测到与实验仅差 0.05 K。沿着这条线索，研究者又找到了 Au、Pd 和 Rh 三个同族成员。模型能分清它们的先后吗？这个独立研究库跟踪 [Cornell AI‑MI 的四个公开项目](https://github.com/ai-materials-institute)，把原始论文、代码和可复算的数值放到一起。

**本期发现。** 四通道模型回算 Pt 为 2.9339 K，却排错了三个后续成员的顺序。换用全部 21 个二阶通道，三个均值的顺序与实验相符，温度跨度却只有 **0.0174 K**，实验跨度为 **1.50 K**。考虑预测间的相关性和观测噪声，模型给这个顺序的概率仅为 **19.13%**。再把 PdPb₂Bi₂ 的 16 个混占位点逐一展开，可以直接检验模型究竟分得清哪些排布。

> 本文由 Jiasheng Fu 的独立研究库维护，与 Cornell、AI‑MI 和原项目作者无隶属关系。文中区分论文测量、作者预测、本站计算和研究建议。文献和代码核查截至 2026-12-31。本站没有合成样品，未进行低温测量，也没有重新训练基础模型。

## 四个问题，四个答案

| 问题 | 复算结果 | 依据 |
|---|---|---|
| 命中 PtPb₃Bi 后，四通道模型能分清三个同族成员吗？ | 实测相差 1.50 K，模型只拉开 **0.106 K**，顺序也不对 | [同族检验](#family) |
| 换成 21 通道，顺序排对了，模型有把握吗？ | 实测顺序的概率只有 **19.13%**，完全相反的顺序有 19.06% | [排序概率](reports/zh/benchmark.md) |
| 交换铅和铋，模型看得出来吗？ | 1,674 种不等价排布，模型输入只有 **222** 种组合 | [原子排布](reports/zh/ordering.md) |
| 名义 95% 的区间，真的覆盖 95% 吗？ | 总体 71.8%，预测超过 10 K 时只有 **45.8%** | [区间校准](#intervals) |

## 两个可以动手的实验

<table>
<tr>
<td width="50%" valign="top"><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/ordering.html"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/preview/ordering-zh-dark.webp"><img src=".github/preview/ordering-zh-light.webp" alt="原子排布实验。左侧是两层晶胞，右侧是三套模型的读数" width="480"></picture></a></td>
<td width="50%" valign="top"><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/benchmark.html"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/preview/benchmark-zh-dark.webp"><img src=".github/preview/benchmark-zh-light.webp" alt="模型对照实验。左侧是实测与均值，右侧是六种排序的概率" width="480"></picture></a></td>
</tr>
<tr>
<td valign="top"><b>换两个原子，模型能看出来吗？</b><br>交换 Pb 和 Bi，查看 12,870 种排布、1,674 个对称不等价代表和三套势模型的能量。<br><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/ordering.html">打开实验</a> · <a href="reports/zh/ordering.md">研究记录</a></td>
<td valign="top"><b>顺序排对了，模型有把握吗？</b><br>比较六种排序、七种预测方法、865 条留出记录及区间宽度。<br><a href="https://felixjiashengfu.github.io/aimi-materials-observatory/benchmark.html">打开实验</a> · <a href="reports/zh/benchmark.md">研究记录</a></td>
</tr>
</table>

[离线阅读与导出](site/README.md) · [四页简报源文件](site/brief.typ) · [数据字典](evidence/README.md) · [本期版本快照](evidence/updates-2026-12-31.json)

## 阅读入口

| 项目 | 核心问题 | 两份完整报告 | 交互网页 |
|---|---|---|---|
| [sci-llm](https://github.com/ai-materials-institute/sci-llm/tree/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4) | 原文是否真的测到了这个温度？ | [中文](reports/zh/sci-llm.md) · [English](reports/en/sci-llm.md) | [判读八个答案](https://felixjiashengfu.github.io/aimi-materials-observatory/sci-llm.html) · [EN](https://felixjiashengfu.github.io/aimi-materials-observatory/en/sci-llm.html) |
| [GraphletDatabase](https://github.com/ai-materials-institute/GraphletDatabase/tree/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623) | 怎样比较两种晶体的局域环境？ | [中文](reports/zh/graphlet-database.md) · [English](reports/en/graphlet-database.md) | [切换分箱与通道](https://felixjiashengfu.github.io/aimi-materials-observatory/graphlet-database.html) · [EN](https://felixjiashengfu.github.io/aimi-materials-observatory/en/graphlet-database.html) |
| [GP-Tc](https://github.com/ai-materials-institute/GP-Tc/tree/a71e4b9427f6cdd09b70925c89420c6be538b9fa) | 预测给了多少新信息？ | [中文](reports/zh/gp-tc.md) · [English](reports/en/gp-tc.md) | [检验预测区间](https://felixjiashengfu.github.io/aimi-materials-observatory/gp-tc.html) · [EN](https://felixjiashengfu.github.io/aimi-materials-observatory/en/gp-tc.html) |
| [nequix 分叉](https://github.com/ai-materials-institute/nequix/tree/e997361234f7707e316904057fa1f77a36d2a4fa) | 能量、力与曲率在哪些条件下相容？ | [中文](reports/zh/nequix.md) · [English](reports/en/nequix.md) | [查看位移与力](https://felixjiashengfu.github.io/aimi-materials-observatory/nequix.html) · [EN](https://felixjiashengfu.github.io/aimi-materials-observatory/en/nequix.html) |

如果想从化学直觉入手，先看下面的家族实验和 Pt 周围的九个近邻。想复核模型，直接到 [区间覆盖率](#intervals) 和 [独立实现](experiments/regression.py)。想判断项目最近是否改变，进入 [跟踪页](https://felixjiashengfu.github.io/aimi-materials-observatory/tracking.html) 对照五个上游提交。

## 目录

[01 实验起点](#discovery) · [02 证据边界](#scope) · [03 晶体结构](#crystal) · [04 通道与距离](#channels) · [05 分类和回归](#posterior) · [06 同族检验](#family) · [07 区间校准](#intervals) · [08 文献证据](#literature) · [09 声子与力](#forces) · [10 下一轮研究](#next) · [11 复现与跟踪](#reproduce)

<a id="discovery"></a>
## 01 实验起点｜先问 2.98 K 是怎么知道的

[Lesser 等，Nature Materials](https://doi.org/10.1038/s41563-026-02819-9) 报道的 GP‑Tc 以晶体局域环境预测超导性质。研究团队选择 PtPb₃Bi 做实验，预测类别分数 0.756、转变温度 2.93 K。实验样品在 **2.98 K** 附近出现转变。图 4c 展示磁化率响应，图 4d 给出输运证据。结合两种测量能减小仅靠局部导电通道判定体超导的风险。原文还给出退磁修正和磁场依赖信息，可在 [补充材料 VI.D](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf) 查到。

### 跟进 01　同一化学式，测量判据能差多少？

[Srivastava 等的独立预印本](https://arxiv.org/abs/2604.04653v1) 在多晶 PtPb₃Bi 上给出了三个读数。按图 1 和补充文字分别保留测量判据，得到下表。这里的括号按原文保留。

| 样品与判据 | 报告的转变 / K | 与作者预测 2.93 K 的绝对差 / K |
|---|---:|---:|
| 原研究单晶，磁化率与输运 | 2.98 | 0.05 |
| 另一团队多晶，电阻降至零 | 3.08(1) | 0.15 |
| 同一多晶研究，1 mT 磁化 | 3.01(1) | 0.08 |
| 同一多晶研究，零场比热跃变 | 2.96(4) | 0.03 |

多晶论文内部三个中心值相差 0.12 K。这个跨度是不同观测定义之间的差异，不能当作测量不确定度，也不能算成三次独立发现。若评价绝对误差，先约定测量判据，再打开预测。这里保留原研究的 2.98 K 作为主比较值。[结构化记录](evidence/criteria.json)

### 发表顺序与发现顺序

| 时间 | 可核实的进展 | 能支持的判断 |
|---|---|---|
| 2025-10 起 | [GP‑Tc 预印本记录](https://arxiv.org/abs/2510.07373v3) | 结构描述、概率筛选与 Pt 化合物发现 |
| 2026-06-24，08-19 在线发表 | [同族预印本](https://arxiv.org/abs/2606.26258v1) 与 [Chemistry of Materials 正式版](https://doi.org/10.1021/acs.chemmater.6c01826) | 化学替代将线索拓展到 Au、Pd、Rh |
| 2026-12-16 | [GP‑Tc 期刊版](https://doi.org/10.1038/s41563-026-02819-9) 和 [公开同行评议](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM2_ESM.pdf) | 作者说明最初候选排名与后续结构家族探索的关系 |

同族论文先于 GP‑Tc 的期刊版上线。审稿回复第 5 条明确解释了工作沿革。三种新成分没有出现在原来的 ICSD 排名库中，因此不能把它们计作三次事先点名预测成功。

<a id="scope"></a>
## 02 四个项目分别能提供什么证据

[Cornell 的研究计划](https://aimi.cornell.edu/research/) 还包括软材料、合成和基础设施。这里围绕四个公开仓库做交叉研究，连线表示本库提出的验证顺序。上游没有宣称这四个仓库已经接成一条全自动流水线。

| 可用资料 | 能回答的问题 | 必须补上的证据 |
|---|---|---|
| 原始论文、图表、样品条件 | 这份材料有没有做过测量 | 对应晶相、实验判据、温度下限 |
| CIF、占位、元素表 | 哪些局域环境相似 | 共享分箱、周期像、参考集范围 |
| 图直方图、对称特征、GP | 分类分数和温度分布是多少 | 独立测试、区间校准、筛选总体 |
| 等变势模型、力与 Hessian | 一个几何构型的局部力学响应如何 | 弛豫、超胞和第一性原理对照 |
| 磁性、输运、热容 | 多种观测是否指向同一体相转变 | 多样品复测、相鉴定、杂质排除 |

GP‑Tc 的论文在查先例时使用了 Edison 的检索方案，代码另有 [precendent_search 目录](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/precendent_search/README.md)。`sci-llm` 的计分器可以帮助检验这种任务，不能由此断言论文运行了相同的代码。`nequix` 有单独的原作者与训练数据，它在本报告中承担力学对照。

<a id="crystal"></a>
## 03 晶体结构｜把补充表里的四行变成 20 个原子

PtPb₃Bi 的精修晶胞属于四方 P4₂/mnm，第 136 号空间群。室温晶格常数 a=b=11.4557 Å、c=4.0836 Å。独立位点按 4f、4f、8i、4g 展开得到 4 Pt、12 Pb、4 Bi，共四个化学式单位。体积 a²c=535.9033 Å³，与表 S6 的 535.90(6) Å³ 相符。

[重建程序](experiments/structure.py) 从表 S7 小数坐标出发，独立用库函数和 3 × 3 × 3 周期像枚举。取首个 Pt 为中心，在 3.10 Å 球内得到四组距离。打开 [三维近邻图](https://felixjiashengfu.github.io/aimi-materials-observatory/#crystal-view) 可以拖动旋转，查看 [每个原子的位移向量](evidence/ptpb3bi.json)。

| 中心到邻居 | 枚举距离 / Å | 枚举个数 | 期刊补充表 S9 的重数 |
|---|---:|---:|---:|
| Pt–Pt1 | 2.81084 | 1 | 1 |
| Pt–Bi1 | 2.82523 | 2 | 2 |
| Pt–Pb2 | 2.94884 | 2 | 1 |
| Pt–Pb1 | 2.98195 | 4 | 4 |

四组距离均与精修表相合。2.94884 Å 处两条向量互换 x 和 y 分量，方向不同。表 S9 标为选取的原子间距，列出的该重数为 1。我们保留这个差异，等待原始结构或作者对计数约定的补充。此处的球形截断只用于核对几何。模型仍执行原来的 Voronoi 定义。

<a id="channels"></a>
## 04 局域化学｜79 个通道为何不能直接接到 67 个通道

一阶图描述单个位点，二阶描述近邻对，三阶取一个中心和两名邻居。以电子亲和能差为例，两个晶体即使组成相同，把元素放在不同位点也会改变异种接触的比例。分布能保留均值丢掉的多峰结构。这个描述符提供化学相关性，不能直接推出配对机制。

[Graphlet‑MP 数据集](https://doi.org/10.5281/zenodo.20532978) 将 10 种元素属性组合为 10+21+48=79 个通道。[GP‑Tc 特征表](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/FEATURE_INDEX_MAPPING.md) 给出 10+21+36=67 个通道。差别恰是 12 项三阶偏度。每条曲线又有 20 个箱，每个箱存中心和高度。11 个位点对称性特征在模型中独立处理。

| 选中的二阶通道 | GP‑Tc 的下标 | 本次 79 通道中的下标 |
|---|---:|---:|
| 电子亲和能绝对差 | 13 | 15 |
| 平均原子量 | 18 | 3 |
| 平均周期表列号 | 26 | 10 |
| 原子间距离 | 30 | 74 |

新项目应该从通道名恢复映射，并核对各自的箱中心。设每个通道总质量为 1，共享箱中心为 x，两条分布为 p 和 q。每跨过一个箱的边界，要搬运的净质量就是此处的累计差。

$$
W_1(p,q)=\sum_{i=1}^{B-1}(x_{i+1}-x_i)\left|\sum_{j=1}^{i}(p_j-q_j)\right|.
$$

我们用硅、锗、NaCl、MgO 等八份几何输入生成 8 × 79 × 20 × 2 张量。独立累积和与上游最优传输结果最大差约 7.11 × 10⁻¹⁵。名称对齐、使用相同测试参数并关掉对称项后，两个仓库的直方图核矩阵最大差约 2.22 × 10⁻¹⁶。平移硅、扩成超胞，距离仍为零。硅晶格常数从 5.43 变到 5.45 Å 时，四条选中通道也都没有分辨出形变。前者检验不变性，后者暴露离散表示的分辨率。[原始矩阵与分箱实验](evidence/graphlets.json)

[Zenodo 清单核查](evidence/zenodo.json) 还独立配对了 149,082 份局域图和 149,082 份直方图，未配对 ID 为零。这里只解析清单并验证其摘要。没有下载、解压并逐个核对约 62 GB 的原始 JSON。

<a id="posterior"></a>
## 05 概率模型｜点预测、置信分数与预测宽度

[3DSC 数据研究](https://doi.org/10.1038/s41597-023-02721-y) 说明了把实验转变温度映射到 ICSD 或计算结构的困难。人工掺杂常常只调占位，不知道局域坐标是否已随之弛豫。GP‑Tc 进一步筛掉相互矛盾的结构代理。分类标签有 5,733 条，回归只使用 4,325 个非零转变样本。因此回归均值不能单独作为“发生超导的概率”。

对直方图先计算各通道 W₁，再将指数核加权相加，乘以位点对称性的径向基核。用 k 表示新结构与训练结构的协方差向量，m 表示常数均值，K 是训练协方差，η² 是观测噪声方差。

$$
A=K+\eta^2 I,\qquad \mu_*=m+k^\top A^{-1}(y-m\mathbf1),\qquad
s_y^2=k_{**}-k^\top A^{-1}k+\eta^2.
$$

这个式子给出一个直接检查。若查询与训练数据的协方差很小，均值会退回 m，方差几乎不收缩。此时一个看起来很准确的数字，也可能只提供很少的结构特异信息。

| 结果来源 | 数字 | 适用范围 |
|---|---|---|
| [期刊图 2](https://doi.org/10.1038/s41563-026-02819-9) | 全模型 R² 约 0.93，剪枝四项 0.922 | 论文中的模型与特征选择实验 |
| [保存的模型统计](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/Trained%20Models/Regressor_4-2odr_all-sym/performance_stats.json) | R² 0.90826，MAE 3.95338 K | 四个直方图通道加全对称性 |
| [独立后验重算](evidence/gp.json) | R² 0.90841，MAE 3.93917 K | 3,460 训练、865 测试，种子 2 |
| [独立分类重算](evidence/classification.json) | AUROC 0.8197，Brier 0.1433 | 4,586 训练、1,147 测试，冻结诱导点 |

我们没有强行把三组回归结果对齐。双精度实现与原 GPyTorch 类在缩小的对照问题上，最大预测均值差约 10⁻¹² K，最大分类概率差低于 10⁻¹⁵。完整测试与存档指标仍有小差异，具体原因待查。阅读 [数学推导、源码和交叉检查](reports/zh/gp-tc.md)。

<a id="family"></a>
## 06 核心实验｜命中 Pt 后，接下来三种谁最高

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/family-zh-dark.svg"><img src="docs/assets/family-zh.svg" alt="四种同族材料的测量与重算。虚线为常数均值" width="960"></picture>

图中绿色圆点来自 [Pt 的测量](https://doi.org/10.1038/s41563-026-02819-9) 和 [Au、Pd、Rh 同族实验](https://doi.org/10.1021/acs.chemmater.6c01826)，橙色方块来自固定权重的回顾性计算。后者使用 [精修占位及坐标](https://arxiv.org/abs/2606.26258v1)，没有把三个实验温度输入预测器。

| 精修组成 | 分类分数 | 回算均值 / K | 预测标准差 / K | 实测 / K |
|---|---:|---:|---:|---:|
| PtPb₃Bi | 0.7597 | 2.934 | 5.026 | 2.98 |
| AuPb₂.₆₈Bi₁.₃₂ | 0.7547 | 2.935 | 5.026 | 4.9 |
| PdPb₂Bi₂ | 0.7548 | 2.848 | 5.000 | 4.2 |
| RhPb₁.₄₈Bi₂.₅₂ | 0.6923 | 2.953 | 5.015 | 3.4 |

**第一项检查，比较常数。** 对 Pt，m=2.96514 K，结构与训练标签贡献的修正为 −0.03125 K。得到的潜方差仍为先验的 99.76%。该样品的分类与实验线索值得关注，但四通道回归的温度精度不能只用这一次吻合来说明。

**第二项检查，比较同族排序。** 三个后续成员的实测顺序为 Au > Pd > Rh，模型顺序为 Rh > Au > Pd。四通道回归器 MAE 为 1.255 K，使用自身的常数均值则为 1.202 K。三例都已经知道有超导性，这个检验不能估计发现率，更不能否定结构类型作为实验线索的价值。

**第一期的混占抽样。** 对 PdPb₂Bi₂，保持坐标不动，把 16 个 Pb/Bi 位点分为 8 个 Pb 与 8 个 Bi。12 种随机有序排布得到 2.883–3.361 K，7 种超过分类阈值 0.75。局域化学与对称性同时改变，未进行构型弛豫或玻尔兹曼加权。这个区间只表示输入表示的敏感性。Ni 取代物形成不同的 Pnma 结构，不能把“换相”算成“没有超导”。

### 跟进 02　预测均值排对了，能分辨出两个温度吗？

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/ranking-zh-dark.svg"><img src="docs/assets/ranking-zh.svg" alt="GP21 对照实测值和六种排序的联合概率" width="960"></picture>

[同一划分下的第二套回归器](reports/zh/benchmark.md) 把 Au、Pd、Rh 分别预测为 3.209475、3.209200 和 3.192100 K。Au−Pd 的均值只有 0.000276 K，模型给这个差值大于零的概率约 50.001%。三元联合分布中，实测顺序占 19.13%，完全相反的顺序占 19.06%。多列几位小数只为让排序可复核。[协方差和六种排列](evidence/benchmark.json)

### 交换铅铋位点，固定化学式

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/ordering-zh-dark.svg"><img src="docs/assets/ordering-zh.svg" alt="两个对称不等价排布的分层晶胞与固定模型结果" width="960"></picture>

[排布实验](reports/zh/ordering.md) 检查了固定 20 原子晶胞中的全部 8 Pb、8 Bi 分配。每一种都独立生成二阶直方图和对称性向量。三套势模型各算 1,674 个不等价代表，并对原来的 12 种抽样和两种保留母相对称性的排布做固定晶胞弛豫。1,674 个代表在三套 GP 输入中只留下 **222** 种不同的输入组合。图中 5369 和 4D99 的 GP 输入分别相同，MP‑1 单点能却相差 11.547 meV/原子。此例按最大能量差挑选，不能用来估计这种现象有多常见。

**还有一个坐标问题。** 在一个周期晶胞中，分数坐标 0.99999998 与 0.00000002 只隔着 0.00000004。原位点比较直接相减，会把边界两侧判得很远。对 MP‑1 弛豫的 14 个起点，GP21 弛豫前后预测变化绝对值的中位数为 1.52397 K。只把查询端的位点匹配改为最近周期像，中位数降到 0.00126 K。将 42 个末态整体平移后用上游代码重新提取，位点向量也全部与周期像对照吻合。[切换两种判定](https://felixjiashengfu.github.io/aimi-materials-observatory/ordering.html#boundary)

<a id="intervals"></a>
## 07 预测区间｜最想优先测试的样本，误差却更难控制

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/coverage-zh-dark.svg"><img src="docs/assets/coverage-zh.svg" alt="865 条观测的名义覆盖率和经验覆盖率，按预测温度分组" width="960"></picture>

对每条留出观测，取含噪声的高斯预测区间。若名义 95% 具有良好校准，许多同类样本中应约有 95% 被区间覆盖。固定权重的 865 条测试样本中只有 **621 条，71.8%**。按 557 个元素集合做 4,000 次有放回重采样，覆盖率的 2.5% 与 97.5% 分位为 67.6% 和 76.0%。

| 预测均值分段 | 记录数 | MAE / K | 平均预测标准差 / K | 名义 95% 的实际覆盖 |
|---|---:|---:|---:|---:|
| ≤10 K | 485 | 1.78 | 2.80 | 447 / 485，92.2% |
| >10 K | 380 | 6.70 | 1.88 | 174 / 380，45.8% |

高预测段的平均预测标准差更小，实际绝对误差却更大。这一结论只针对现有权重和测试划分，不能外推成全部 ICSD 高温候选的命中率。10 K 是论文使用的筛选界限之一。

我们进一步做了 [100 次校准试验](experiments/calibration.py)。把原测试集按元素集合分成不相交的校准组与评估组，重复切半。参考 [分割保形预测](https://arxiv.org/abs/2107.07511) 取校准残差分位数。表中为各列的中位数，宽度为上下界之差。

| 区间方案 | 覆盖率 | 平均全宽 / K | 预测 >10 K 的覆盖率 |
|---|---:|---:|---:|
| 原高斯 | 71.90% | 9.38 | 45.19% |
| 一个统一半宽 | 95.08% | 32.77 | 89.55% |
| 按模型标准差缩放 | 95.01% | 40.05 | 88.74% |
| 按预测温度分段 | 95.30% | 26.37 | 95.71% |

分段方案值得下一轮盲测。代价也很具体，平均全宽从约 9 K 增到约 26 K。此方法是在查看当前样本后提出，100 次拆分共用同一批历史记录，没有新的外部测试，也不能保证分布改变时仍有相同覆盖率。

### 把覆盖率和宽度一起复核

第二期在同一批 865 条记录上比较两套权重，GP21 的 MAE 为 3.581 K，GP4 为 3.939 K。名义 95% 的区间分别覆盖 708 和 621 条，平均全宽为 15.44 和 9.38 K。在 GP4 预测不超过 10 K 的固定子集上，GP21 多覆盖 27 条，计入宽度后的区间评分却更差。[查看七种分组的成对对照](https://felixjiashengfu.github.io/aimi-materials-observatory/benchmark.html#test-title)

<a id="literature"></a>
## 08 文献审计｜同一个数字可以支持相反的结论

假设样品降到 2 K 没有转变。把它记作“2 K 发生超导”，正负含义就反了。没有检索到文章时，连“测到了 2 K”的证据都没有。应把 Tc、最低未见转变的 Tcn、未知分成三种状态，另存晶相、场强、测量方法和出处。

我们用 [sci-llm 计分器](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/score_web_search_csv_format.py#L193-L267) 运行八个合成例子。参考值为 10 K 时，10.009 K 得两分，10.011 K 得一分。返回 10 与 99 也得两分，且八个输入都未提供引用。分值反映类别和数值，必须另算引用与逐条证据匹配。

对 [SuperCon extraction 公开快照](https://huggingface.co/datasets/kilian-group/supercon-extraction/tree/b5e3e12d2354540dfc88d859c2cf105afcfb53f7) 的逐条统计中，1,329 个文献编号共有 31,761 条属性，2,291 条方法字段非空，174 条带图表定位。化学式可以没有单位，正文数据也可能没有图号。字段填充率不能代替正确率。[八个输出与字段审计](evidence/scoring.json)

一个实际案例是 SrNiO₂。论文的 **51.5 ± 4.16 K 是预测值**。正文提及的 CmCm 与四方描述存在歧义。[1976 年的结构文献](https://doi.org/10.1002/zaac.19764260207) 给出 Cmcm，[国际晶体学表](https://it.iucr.org/A/ch2o3v0001/sgtable2o3o063/) 将其列为正交第 63 号。要先确认推理用的坐标、空间群及相，才有条件讨论与 P4/mmm 的差异。

<a id="forces"></a>
## 09 力学检查｜能量面有多弯

[Nequix 原作者](https://arxiv.org/abs/2508.16067v2) 使用等变模型预测原子能量贡献。力是能量的负梯度，力对位移的负导数给出 Hessian。[PFT 的 ICML 论文](https://proceedings.mlr.press/v306/koker26a.html) 通过随机抽取 Hessian 列进行声子微调。表 1 报告联合训练让最高声子频率的 MAE 从 24 降至 12 K，此处 K 表示频率对应的能标。表 4 显示不联合训练时，另一项稳定性分类的 F1 从 0.751 降为 0.301。

取 5.43 Å 的硅原胞，令首个原子沿 x 位移 ±0.005 Å。以两侧力的差除以 0.010 Å，检查同一模型的自动微分。对 PtPb₃Bi 则固定室温精修坐标，另算原子受力。

| 检查点 | Si 自动微分 / eV Å⁻² | Si 力差分 / eV Å⁻² | PtPb₃Bi 最大力 / eV Å⁻¹ |
|---|---:|---:|---:|
| MP‑1 | 11.62322 | 11.62387 | 0.32684 |
| MP‑1 PFT | 13.06272 | 13.06285 | 0.29521 |
| PFT 无联合训练 | 13.22390 | 13.22417 | 0.16057 |

三组最大力都出现在 Pb。现有数据没有给出同设置的 DFT 真值。力较小不能直接推出相更稳定，单个曲率也无法给出整个声子谱或电子声子耦合。两棵代码树运行同一权重的记录见 [AI‑MI](evidence/nequix.json)、[上游](evidence/nequix-parent.json) 和 [Pt 单点](evidence/forces.json)。

<a id="next"></a>
## 10 未来一轮，哪些结果会改变判断

| 研究问题 | 保留的对照 | 决策规则 |
|---|---|---|
| 同族排序能否超过均值？ | 常数、近邻、组成、GP4、GP21 和独立新模型 | 先按原型和发表时间留出，再比较同族排序与绝对误差 |
| 校准能否用于实验排期？ | 原高斯、统一半宽、标准差缩放和分段残差 | 同时看两段覆盖、宽度与区间评分；若不能缩小候选范围，暂不按均值排队 |
| 文献系统是否真正核对条件？ | 隐藏供数系统，对 60 条正例、下限与未知混合记录双人核对 | 只有样品、条件、数值和来源都通过才记为支持 |
| 混占改变结果的原因是什么？ | 更大超胞、成分偏差、局部结构测量和 DFT 力 | 分离几何与对称性贡献，在构型不稳时保留多种可能 |
| 声子能否作为独立筛选？ | 相同理论设置的 DFT 力、不同超胞与位移 | 软模若对计算设置敏感，先标不确定，保留候选 |

[AutoSuperCon](https://arxiv.org/abs/2611.15627) 可以扩展文献候选池，[原胞线性响应](https://arxiv.org/abs/2610.23545) 可以检验有限超胞误差，[轨道哈密顿量预筛](https://arxiv.org/abs/2608.02426) 提供了常规电声耦合方向的独立对照。这三项为外部预印本，尚未接入本库计算。上述计划属于本库建议。

<a id="reproduce"></a>
## 11 复现与持续跟进

```bash
git clone https://github.com/FelixJiashengFu/aimi-materials-observatory.git
cd aimi-materials-observatory
python3 scripts/verify.py
python3 scripts/check_updates.py
```

第一条 Python 命令离线检查结果、双语结构、链接和页面。第二条只读查询公开来源，对比固定快照，列出待复核变化。网页也能按需读取五个 GitHub 仓库的默认分支状态。新的提交不会自动变成已经核实的研究结论。

| 可复查内容 | 入口 |
|---|---|
| 全部科学脚本、两套隔离环境、数据获取和误差容忍 | [experiments/README.md](experiments/README.md) |
| 提交时间、完整 SHA、原始结果与出版物 | [版本锁](evidence/sources.json) · [文献](REFERENCES.md) · [结构化结果](evidence/) |
| 后续线索、验证清单、按日期追加记录 | [跟进日志](TRACKING.md) · [线上状态](https://felixjiashengfu.github.io/aimi-materials-observatory/tracking.html) |
| 重建网页与离线阅读 | [构建说明](site/README.md) · [中文入口](docs/index.html) · [英文入口](docs/en/index.html) |

[上游项目](https://github.com/ai-materials-institute) 和各论文的作者保留各自成果的署名与权利。本库仅收录独立撰写的分析、复算脚本、派生统计和根据公开表格重建的几何。受限 ICSD 文件、整篇论文、模型权重和 API 凭据均不随库分发。引用实验结果请优先引用原文，引用本库新增分析时请注明提交版本与日期，条目见 [CITATION.cff](CITATION.cff)。
