# GraphletDatabase｜把晶体局域环境变成可比较的分布

**中文** · [English](../en/graphlet-database.md) · [交互阅读](https://felixjiashengfu.github.io/aimi-materials-observatory/graphlet-database.html) · [研究总览](../../README.md)

> 两份直方图都叫“键长”仍然可能无法直接比较。先核对邻居、计数、箱中心和通道顺序，再谈模型。本次从八份自建 CIF 生成张量，按名称选出四个通道后，用两套独立代码计算相同的核矩阵。

## 01 为什么保留分布

想象两种假想材料。甲有一半 2 Å 的短键和一半 4 Å 的长键，乙的键长全是 3 Å。均值都是 3 Å，局域环境却不同。把甲的概率质量搬到乙，两个方向各移动一半质量、各走 1 Å，总成本为 1 Å。这是保留完整分布最直观的理由。

[Panigrahi 等的预印本](https://arxiv.org/abs/2606.10195v1) 把这种表示推广到无机晶体。代码 [GraphletDatabase](https://github.com/ai-materials-institute/GraphletDatabase/tree/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623) 负责从 CIF 生成局域描述符与距离，[Graphlet‑MP](https://doi.org/10.5281/zenodo.20532978) 则是预先算好的数据。材料来自 Materials Project 的计算结构。实验样品结构、部分占位和测量条件仍要从各自来源补齐。

## 02 一条 CIF 如何变成 79 条曲线

[构造函数](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_core.py#L888-L925) 用 pymatgen 读入结构并约化到原胞，依次构造单位点、相邻对、中心与两个邻居，然后用元素表生成带重数的特征值。周期边界外的相邻原子可以是相邻晶胞中的像。

[邻接筛选](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlets.py#L207-L248) 先保留 Voronoi 权重至少 0.01 的接触，再要求距离小于 1.5 倍两原子半径之和。通过权重筛选后若出现小于 1 Å 的距离，该实现抛出异常。不同半径表、占位和阈值都会改变图。靠近界限的微小形变可能改变边数。

| 阶数 | 局部对象 | 表示 | 通道数 |
|---|---|---|---:|
| 一阶 | 位点 | 10 种元素属性 | 10 |
| 二阶 | 邻接对 | 每种属性的均值、绝对差，另加距离 | 2 × 10 + 1 = 21 |
| 三阶 | 中心与两邻居 | 元素属性、三条边和三个内角各自的均值、标准差、偏度及峰度 | 4 × (10 + 2) = 48 |

总计 79。三阶每个中心贡献 d(d−1)/2 对邻居。四配位中心给出 6 个组合；若高配位中心由 12 邻居减到 11，组合数从 66 跌至 55。这里的三元组只要求两条中心边成立。

[分组键](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlets.py#L439-L469) 对两条中心边取到 0.1 Å，对顶角取到 10°。这一步决定哪些几何对象按重数合并。随后用参考集定义的直方图箱中心离散化，是另一步。不能把“分组精度”当成最终箱宽。

## 03 两个可用纸笔检查的冗余

三角形三个内角的平均值固定为 60°，这条均值通道不能单独区分通常的非退化三角形。角度标准差仍能区分 60°、60°、60° 与 30°、60°、90°。因此要先看特征的定义和方差，再解释长度尺度。

另一个例子涉及峰度。对三个数减去均值后得 a、b、c，满足 a+b+c=0。由 c=−a−b 展开可知

$$
a^4+b^4+c^4=\tfrac12(a^2+b^2+c^2)^2,\qquad
\frac{m_4}{m_2^2}-3=-1.5.
$$

这里的中心矩按样本个数 3 取平均，且方差非零。[实现](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlets.py#L613-L647) 在三值标准差大于 10⁻⁶ 时使用 SciPy 默认超额峰度，否则填 0。由此，单个三元组的峰度主要区分近似常量与非常量。按晶体汇总后，两类组合的比例仍可能有用。不能只凭 79 这个数字推断有 79 个独立信息来源。

## 04 共享分箱与一维最优传输

[参考集构箱函数](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_core.py#L1062-L1136) 汇总各通道的值和重数并排序键名，默认 20 箱。[编码函数](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_core.py#L1257-L1336) 把各值分配到最近的中心。新材料超出参考范围时应记录触边计数。多个远端值都可能进入最后一箱。仅保存直方图无法还原它们之间的真实差距。

张量维度为材料数 × 通道数 × 箱数 × 2，最后一维是中心和高度。先去掉填充位，再将每个非空通道归一化到总质量 1。对共享递增网格 x，一维 Wasserstein‑1 距离可用累计分布手算。

$$
W_1(p,q)=\sum_{i=1}^{B-1}(x_{i+1}-x_i)\left|\sum_{j=1}^{i}(p_j-q_j)\right|.
$$

以 0、1、2 为箱中心，p=(1/2,1/2,0)，q=(0,1/2,1/2)。两个区间的累积差都是 1/2，距离为 1。若箱宽翻倍，物理距离变成 2。把距离除以箱宽会还原为一个箱的平均搬运量。形状相同并不保证单位相同。

论文定义了按箱宽归一的比较方式。代码 [pairwise_material_emd_vectors](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_emd.py#L579-L613) 的 `bin_widths` 可以为空。下节报告原始坐标下的逐通道距离。跨单位的通道不能不加说明地直接相加。GP‑Tc 还要按训练集统计量标准化坐标。

## 05 79、67 和 4 分别出现在哪里

[GP‑Tc 特征表](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/FEATURE_INDEX_MAPPING.md) 给出 10+21+36=67 条直方图。三阶只含均值、标准差、峰度。与本次 79 通道名单取差，恰好多出 12 条三阶偏度。11 个位点对称性指标另存。不同任务还会挑选通道子集。

| 回归特征 | GP‑Tc 零基编号 | 本次 79 通道零基编号 | 直接沿用原编号会取到 |
|---|---:|---:|---|
| `EA_abs_2_ord` | 13 | 15 | `Column_std_3_ord` |
| `AtomicWeight_mean_2_ord` | 18 | 3 | `EA_mean_3_ord` |
| `Column_mean_2_ord` | 26 | 10 | `IP_skew_3_ord` |
| `bond_len_2_ord` | 30 | 74 | `NValence_kurt_3_ord` |

本次编号来自实际返回的 `hist_names`。改变参考集合后应重新查名。生成生产输入时，还要继承原模型的原子属性表、邻居定义、分类和回归各自的箱中心、训练缩放以及位点对称性。下面的测试只验证直方图核。

## 06 八个输入，三种实现

[实验脚本](../../experiments/crystals.py) 构造金刚石型 Si 和 Ge、岩盐型 NaCl 和 MgO，晶格常数分别是 5.43、5.66、5.64、4.21 Å。这四份结构定义参考箱。额外输入为 Si 整体平移、沿一个晶轴扩成两倍超胞，以及 5.45 和 5.65 Å 的 Si。它们属于几何对照。结果见 [原始矩阵](../../evidence/graphlets.json)。

| 相对原始 Si | 79 通道中 W₁ 大于 10⁻⁷ 的个数 | 二阶键长 W₁ / Å | 四通道核 |
|---|---:|---:|---:|
| 原始、平移、两倍超胞 | 各 0 | 0 | 2.5000 |
| Si，5.45 Å | 1 | 0 | 2.5000 |
| Si，5.65 Å | 3 | 0.06272 | 2.3336 |
| Ge | 22 | 0.06272 | 1.8399 |
| NaCl | 68 | 0.43904 | 0.6502 |
| MgO | 59 | 0.25088 | 0.7779 |

张量为 8 × 79 × 20 × 2。手写累计分布公式与 [POT 距离路径](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_emd.py#L281-L368) 在 5,056 个有序材料对与通道组合上的最大绝对差为 7.11 × 10⁻¹⁵。对上表四通道指定权重 (1, 0.5, 0.25, 0.75) 和尺度 (1, 10, 5, 0.25)，禁用对称性项。[数据库核](https://github.com/ai-materials-institute/GraphletDatabase/blob/53a0e72d4ae65cbda0a311804c7c6b46d4dd4623/src/graphlet_emd.py#L657-L721) 与 [GP‑Tc 核](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/GP_Models/sc_train_gp-main/kernels/new_sg_featurization_sg_emd_kernel.py#L144-L184) 的 8 × 8 矩阵最大差为 2.22 × 10⁻¹⁶。对角线 2.5 是权重和。

5.45 Å 例子尤其重要。结构发生了形变，四个通道没有分辨出来。分箱与通道选择都可能隐藏变化。这个数值对照不能证明两个仓库从任意 CIF 出发可无损互换。

## 07 从数据发布到下一轮验证

[数据说明](https://zenodo.org/records/20532978/files/README_DATASET.md?download=1) 记录 154,879 个初始 CIF。5,621 个近接触、170 个属性缺失及 2 个无邻居导致 5,793 个失败，再去掉 4 条旧标识，剩下 149,082。发布记录指向 `2d5d8e1`；本次检查的是默认分支 `Cleaned` 上晚四次提交的 `53a0e72`。

我们读取 [Zenodo 文件清单](https://zenodo.org/records/20532978/files/MANIFEST.tsv?download=1)，逐个核对条目名、大小字段、校验值格式和材料 ID。图文件与直方图各 149,082 份，交集 149,082，未配对 0，另有三份共享配置。[清单审计结果](../../evidence/zenodo.json) 不能替代解压并核对每个文件的字节，也没有验证每个结构的物理正确性。

我们把同一参考集改用 10、20、40 箱。5.65 Å 的 Si 相对基准的二阶键长 W₁ 依次为 0.12544、0.06272、0.09408 Å；该通道在八个结构中均无端箱计数。5.45 Å 的 Si 在三种分箱下该距离都为零。下一轮应以更多材料考察近邻排序是否改变。以 [PtPb₃Bi 的周期近邻](../../evidence/ptpb3bi.json) 为几何基准时，要注明 3.10 Å 的径向枚举与 Voronoi 筛选是两种定义。复算入口见 [手册](../../experiments/README.md)。

## 08 对称等价和描述符相同是两个检验

在 [PdPb₂Bi₂ 排布实验](ordering.md)中，先用母相对称操作把位点相互映射，再用每个排布的直方图与位点特征判断模型能否区分它们。前者问原子标记能否通过空间群操作重合，后者问两套有限维输入是否逐项相等。后者可能把前者分开的构型合并。

[上游二阶特征实现](https://github.com/ai-materials-institute/GP-Tc/blob/a71e4b9427f6cdd09b70925c89420c6be538b9fa/src/PYGraphlets.py#L278-L326) 用元素对和保留一位小数的距离聚合接触，再把保留的距离分到固定箱中。核只看到这些统计量。实验保留原算法，并逐种核对，避免用晶体对称性直接代替模型输入的等价性。
