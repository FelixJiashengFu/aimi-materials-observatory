# Nequix｜力算得准，声子就一定准吗？

**中文** · [English](../en/nequix.md) · [交互阅读](https://felixjiashengfu.github.io/aimi-materials-observatory/nequix.html) · [研究总览](../../README.md)

> 在晶格常数 5.43 Å 的硅原胞上，三组权重对平衡位置附近的力都很小，沿一个坐标算出的曲率却从 11.6232 变到 13.2239 eV/Å²。只有把一阶导数、二阶导数与目标性质分开检验，才知道一组权重适合做什么。

## 01 先区分分叉和上游

[AI‑MI 分叉 e997361](https://github.com/ai-materials-institute/nequix/tree/e997361234f7707e316904057fa1f77a36d2a4fa) 与 [原作者仓库 df1c588](https://github.com/atomicarchitects/nequix/tree/df1c5888cd30d6aab057ffd2d862a4728d3353df) 的共同祖先是 `a2fa3d0`。[提交对比](https://github.com/atomicarchitects/nequix/compare/df1c5888cd30d6aab057ffd2d862a4728d3353df...ai-materials-institute:e997361234f7707e316904057fa1f77a36d2a4fa) 显示两个方向各有 5 与 60 次独有提交。不能用原作者近期的功能直接描述截图中的分叉。

分叉的 [MCP 服务](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/mcp/server.py#L266-L391) 暴露 CIF 路径或文本预测、模型可用性与状态接口。[结果字段](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/mcp/server.py#L168-L205) 包括总能量 eV、力 eV/Å 和 Voigt 应力 eV/Å³。这里实测的是 Python 计算器，未部署该服务。

分叉已有 [Hessian 底层函数](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/pft/hessian.py#L7-L31)。原作者快照另外在 [ASE 计算器](https://github.com/atomicarchitects/nequix/blob/df1c5888cd30d6aab057ffd2d862a4728d3353df/nequix/calculator.py#L220-L231) 暴露 `get_hessian`，限 JAX 后端。我们让两个代码版本分别读取分叉中的同一批权重，避免混淆模型差异和软件差异。

## 02 能量模型如何得到力

[原论文](https://arxiv.org/abs/2508.16067v2) 报告约 70 万个参数和 100 A100 GPU 小时的训练预算。两个 GPU 各 50 小时等于 100 GPU 小时。它不是普通 CPU 完成训练所需的时间。这里仅在 CPU 推理。

[MP‑1 配置](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/configs/nequix-mp-1.yml#L110-L122) 有 4 层、最高角动量 3、8 个径向基函数，截断半径 6 Å。隐层表示为 `128x0e + 64x1o + 32x2e + 32x3o`。每个角动量 ℓ 的表示有 2ℓ+1 个分量，合计 128+192+160+224=704 个标量分量。e 和 o 指反演宇称。

[节点能量路径](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/model.py#L372-L425) 从原子种类编码出发，用球谐函数表示方向，用 Bessel 基和光滑截断表示距离，经等变消息传递得到每原子的标量贡献。总能量对整体平移与旋转不变，力随旋转一起变换。

$$
E=\sum_i E_i,\qquad F_{i\alpha}=-\partial_{i\alpha} E,\qquad
H_{i\alpha,j\beta}=-\frac{\partial F_{i\alpha}}{\partial R_{j\beta}}.
$$

[能量求导实现](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/model.py#L427-L496) 还对形变求导得到应力。两条曲线在一个点可以有相同的高度和斜率，曲率却相差任意大。例如在原势上加 c(x−x₀)²，x₀ 处能量和力不变，H 增加 2c。只比较平衡几何的一次能量和力，无法检出这个差异。

## 03 PFT 在训练时增加了什么

[ICML 2026 正式论文](https://proceedings.mlr.press/v306/koker26a.html) 将模型的能量 Hessian 与 DFT 有限位移产生的二阶力常数对齐。含 N 个原子的超胞对应 3N × 3N Hessian。完整矩阵有 9N² 个元素。随机取坐标 j 的单位向量 e，用 Hessian 向量积只算一列。

$$
He_j=\left.\frac{d}{dt}\nabla E(R+t e_j)\right|_{t=0},\qquad
L_H(j)=\frac{1}{3N}\sum_i\left|(He_j)_i-(H^{\mathrm{ref}}e_j)_i\right|.
$$

当各列等概率采样时，这个列平均误差的期望是全矩阵逐元素平均绝对误差。实现见 [采列](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/pft/data.py#L8-L51)、[JVP 和损失](https://github.com/ai-materials-institute/nequix/blob/e997361234f7707e316904057fa1f77a36d2a4fa/nequix/pft/train.py#L73-L127)。掩码用于排除补齐节点。联合训练还穿插原能量、力和应力任务，以减少模型遗忘。

| 权重 | 最高频率 MAE / K | 熵 MAE / J mol⁻¹ K⁻¹ | 自由能 MAE / kJ mol⁻¹ | 热容 MAE / J mol⁻¹ K⁻¹ | 稳定性 F1 |
|---|---:|---:|---:|---:|---:|
| Nequix MP | 24 | 32 | 12 | 6 | 0.751 |
| MP PFT，联合训练 | 12 | 14 | 5 | 3 | 0.748 |
| MP PFT，无联合训练 | 10 | 11 | 4 | 2 | 0.301 |

数据来自该文表 1 与表 4。前四列来自 MDR Phonon 留出集，最后一列来自 Matbench Discovery 的独立任务。表中频率以温度等价值表示，不能读成超导转变温度。作者报告的平均改善约 55% 指一组声子相关误差。无联合训练在这些列更低，却牺牲了稳定性分类能力。若模型还要承担结构预筛，应同时报告两套指标。

## 04 硅的双路径导数检查

[脚本](../../experiments/curvature.py) 构造两原子金刚石硅原胞，固定晶胞，沿第一个原子的 x 方向作单坐标位移。ASE 与 JAX 使用仓库自带的 MP 权重，关闭专用 GPU 内核。零位移的最大力分量小于 10⁻⁵ eV/Å。令 h 为位移，中心差分为

$$
H_{0x,0x}\approx\frac{F_{0x}(-h)-F_{0x}(+h)}{2h}.
$$

对联合训练权重，h=0.005 Å 时两侧力为 +0.06531418 和 −0.06531435 eV/Å。差除以 0.010 Å 得 13.06285 eV/Å²。若忘记力定义的负号，就会把正曲率误报成负曲率。

| 权重 | 自动微分 | 力差分，0.005 Å | 绝对差，均为 eV/Å² |
|---|---:|---:|---:|
| MP‑1 | 11.623220 | 11.623874 | 0.000654 |
| MP‑1 PFT | 13.062716 | 13.062853 | 0.000137 |
| MP‑1 PFT，无联合训练 | 13.223904 | 13.224165 | 0.000261 |

[分叉输出](../../evidence/nequix.json) 与 [上游输出](../../evidence/nequix-parent.json) 的自动微分值最大差小于 0.000005 eV/Å²。测试了 0.001、0.002、0.005、0.010、0.020、0.040 Å。小步长有浮点相减误差，大步长会混入高阶项，误差不必单调。

PFT 的该分量比基础模型约高 12.38%。这里只核对同一势能面的两种求导方式。没有独立的硅 DFT 参考时，无法由此判定哪个绝对值更准确。输出形状为 (N,N,3,3)，拉平成矩阵前要先换轴为 (N,3,N,3)。

## 05 在真实精修结构上能做什么

以 [表 S6–S7](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf) 重建的 PtPb₃Bi 为输入，在相同晶胞与坐标做单点计算。每个原子先取三维力向量的模，再对原子取最大值或均方根。[计算脚本](../../experiments/forces.py) 与 [结果](../../evidence/forces.json) 保留了按元素拆分的数值。

| 权重 | 最大原子力 / eV Å⁻¹ | 力的 RMS / eV Å⁻¹ | 最大力所在元素 |
|---|---:|---:|---|
| MP‑1 | 0.32684 | 0.18627 | Pb |
| MP‑1 PFT | 0.29521 | 0.15232 | Pb |
| 无联合训练 | 0.16057 | 0.10922 | Pb |

整体平移后的最大力分量差不超过 4.49 × 10⁻⁶ eV/Å，三次净力范数均低于 2 × 10⁻⁷ eV/Å。净力趋零允许每个原子仍有明显受力。室温精修几何也不必是近零温势能面上的极小值。较小的残余力不能单独证明准确，更不能由此给出 Tc。

## 06 从 Hessian 到声子，还差哪些步骤

实空间力常数要按晶格平移 R 组织，做质量归一和傅里叶变换，得到随波矢 q 变化的动力学矩阵。

$$
D_{ij}(q)=\frac{1}{\sqrt{M_iM_j}}\sum_R\Phi_{ij}(R)e^{i q\cdot R},\qquad
D(q)e_\nu=\omega_\nu^2e_\nu .
$$

单个对角元没有包含模间耦合。固定小原胞中的扰动会随周期复制。检查 Γ 点平移声学模、声学和规则、超胞尺寸、位移幅度及整个 q 路径后，才能讨论哪些软模稳健。虚频还可能受数值容差、结构弛豫或温度影响。[原胞线性响应预印本](https://arxiv.org/abs/2610.23545) 提供了研究有限超胞误差的一条方法线索，不能据此假定 Nequix 分叉已有该实现。

常规电声耦合超导还需要费米面电子态、电子声子矩阵元等信息。[静态轨道预筛研究](https://arxiv.org/abs/2608.02426) 也把后续 DFPT 核验作为独立步骤。对非常规体系，不应预设声子是唯一机制。

## 07 下一轮可证伪的问题

在同一计算设置下先做小规模 DFT 力和位移对照。对 PtPb₃Bi 固定晶胞和弛豫后结构分别比较，区分几何误差与势函数误差。对 Au、Pd、Rh 混占位点先构造明确的有序构型，记录组成偏差。不同权重若连最软模式或受力元素都无法稳定排序，暂缓用它们淘汰候选。

复算见 [环境与命令](../../experiments/README.md)。本次完成 CPU 力、曲率与平移检查，没有重新训练 PFT、计算全布里渊区声子、电子声子耦合或开展低温实验。

## 08 固定组成，比较三套能量排序

[第二期计算](../../experiments/pd_energy.py) 对同一个 Pd₄Pb₈Bi₈ 晶胞的 1,674 个对称不等价代表做单点计算。各列能量都减去同一模型给出的最低值。三套权重的总跨度分别为 22.169、18.767、25.278 meV/原子。MP‑1 与 PFT 的 Spearman 秩相关系数为 0.799，前者最低的排布编号为 11AF，后者为 1E96。编号对应[晶胞记录](../../evidence/pd-cell.json)的位点顺序。

每套权重再用相同的 14 份初态做固定晶胞 BFGS 弛豫，42 次的末态最大原子力均低于 0.015 eV/Å。此条件只检验优化的停止标准。不同模型的相对能存在差异，也没有纳入长程有序、分解产物或自由能。查看[力、能量和末态坐标](../../evidence/pd-energy.json)及[成对结构检验](ordering.md)。
