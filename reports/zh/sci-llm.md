# sci-llm｜怎样证明一项超导测量确实发生过？

**中文** · [English](../en/sci-llm.md) · [交互阅读](https://felixjiashengfu.github.io/aimi-materials-observatory/sci-llm.html) · [研究总览](../../README.md)

> 研究问题是能否把一个温度准确地归给**同一个样品、同一种测量和同一篇原始论文**。我们读取了 1,329 个公开文献编号下的 31,761 条属性记录，用八个合成案例跑了原仓库计分脚本。一个有正确数值、没有任何来源的答案也能拿到两分。这对理解筛选结果有直接影响。

## 01 从一个容易答错的问题开始

“PtPb₃Bi 的转变温度是多少？”答案至少有三个合理数字。作者在筛选时预测 **2.93 K**。随后同一研究团队用磁化率和输运测得 **2.98 K**。在本研究中，输入后来精修的结构，固定公开回归参数，得到 **2.9339 K**。只存 `material, value` 的数据库会把三者混在一起。原始实验见 [图 4c–d](https://doi.org/10.1038/s41563-026-02819-9) 和 [补充材料 VI.D](https://static-content.springer.com/esm/art%3A10.1038%2Fs41563-026-02819-9/MediaObjects/41563_2026_2819_MOESM1_ESM.pdf)，回算见 [GP‑Tc 报告](gp-tc.md)。

| 证据类型 | 主体和时间 | 可回答的问题 | 不支持的推论 |
|---|---|---|---|
| 筛选预测 | 建模时可得的结构 | 哪个材料值得测 | 已经测到转变 |
| 样品测量 | 有具体制备史的样品 | 哪些物性一起改变 | 另一多晶型也如此 |
| 事后计算 | 论文公布的精修坐标 | 此输入能否重现舍入值 | 当时用的就是这份 CIF |
| 未见转变 | 给定条件、检测下限 | 在测试范围内看到了什么 | 所有更低温度都正常 |
| 未检索到 | 所搜语料与截止日 | 还欠缺什么证据 | 该材料已被证伪 |

例如假设论文只写“冷却到 2 K 仍未见转变”，在相同条件且测量灵敏度足够的前提下，低于 2 K 的转变仍可能存在。数据库可保存 `Tcn = 2 K` 作为已测试下限；写入一个 `Tc = 0 K` 的回归标签会人为压低附近材料的预测。完全找不到实验时连这个下限也没有。

## 02 两项任务有不同的分母

[Cornell 的研究说明](https://aimi.cornell.edu/research/)把 Sci‑LLM 设为广义材料知识接口。这里具体检查的是 [代码快照 588d6e9](https://github.com/ai-materials-institute/sci-llm/tree/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4) 里两项有明确输入和评价脚本的任务。仓库名不能当作一个可直接下载的模型权重名。[Gong 等的工作坊论文](https://openreview.net/forum?id=zs4ToEn38m)讨论同类实验。本报告按论文的任务定义与仓库的实现分别标注，未假定每项提交都对应论文运行时版本。

**属性抽取。** 输入原始 PDF，输出一组材料、属性、取值、单位和条件。仓库的 [抽取说明](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/supercon-extraction/README.md) 分开管理 Harbor 任务和参考数据。属性名可能同义，检索候选名后再由模型判断匹配会引入额外误差。因此要保存候选集、匹配判定和数值比较结果，让漏检和误配可以分开追查。

**先例检索。** [任务模板](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/search-template/instruction.md.template)要求 Yes、No 或 Unknown，列出转变温度或最低未见转变温度，并提供来源。论文的检索开发集有 100 个正例与 100 个负例。[抽样脚本](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/create_dev_set.py#L17-L38)按类别分别抽取，固定种子 42。平衡开发集上的正确率不能直接解释成候选库中的阳性预测值。

论文抽取实验的 200 项任务、检索实验的 200 种材料、公开 `full` 划分的 1,329 个文献编号是三组不同的统计单位。另一个 [PNAS 专家问答研究](https://doi.org/10.1073/pnas.2533676123) 检查科研理解能力，任务与这两个计分器也不同。

## 03 怎样读 F1 和两分制

对同一文献，设预测集合中匹配的比例为精确率 P，真值集合中被找回的比例为召回率 R。[按文献合并的程序](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/supercon-extraction/score_f1_cli.py#L43-L84) 同时保存属性与证据层面的分数。

$$
F_1=\frac{2PR}{P+R+10^{-8}}.
$$

若 5 条预测中 3 条匹配了全部 4 条真值中的 3 条，P 为 0.60，R 为 0.75，F1 约为 0.667。先对每篇求 F1 再平均，每篇文献权重相同。汇总全部匹配后再计算会让记录很多的文献贡献更多。比较系统之前需要固定其中一种。

[先例检索 CSV 计分分支](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/score_web_search_csv_format.py#L193-L267)对正例检查最高参考 Tc，对负例检查最低参考 Tcn。若返回列表中任一数满足下面的比较，数值项通过。两数皆为零时单独判等。

$$
d(p,t)=\frac{|p-t|}{\max(|p|,|t|)}\le 0.001.
$$

[最后的分档](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/score_web_search_csv_format.py#L306-L373)把类别正确且数值命中计为 2，只有类别正确计为 1，错类、弃答或错误记为 0，另存原因。此处输入是已经规范为 K 的数值。另一路 [Harbor 内嵌比较器](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/search-template/tests/check_prediction.py#L175-L251)用参考值作分母，在有换算表时还能处理单位。两个函数的边界行为有区别。

## 04 本地检验一，逐条检查返回值

每个用例都在 `sources=[]` 下调用上游 `score_single_file`。这里的 A–H 是虚构测试标识，不能用作材料数据。程序与输入见 [scoring.py](../../experiments/scoring.py)，完整输出见 [scoring.json](../../evidence/scoring.json)。

| 用例 | 真值 | 回答 | 得分 | 解释 |
|---|---|---|---:|---|
| A | Yes，10 K | Yes，10 | 2 | 恰好相同 |
| B | Yes，10 K | Yes，10.009 | 2 | 在相对容差内 |
| C | Yes，10 K | Yes，10.011 | 1 | 仅命中类别 |
| D | No，下限 2 K | No，2 | 2 | 命中 Tcn |
| E | No，下限 2 K | Unknown | 0 | 弃答单独标记 |
| F | No，下限 2 K | Yes，2 | 0 | 数字相同，语义相反 |
| G | Yes，10 K | Yes，10 和 99 | 2 | 多出的值未被这一项惩罚 |
| H | No，下限 2 K | No，空列表 | 1 | 缺少数值 |

这里测的是计分规则。它没有衡量任何语言模型的抽取水平。尤其是 G，若只统计两分率，错误的附加数字在这个分数里看不出来。建议另报多余数值比例、逐条引文支持率与弃答率。论文图 6 与图 7 分别以答对者、检索到正确 DOI 者为分母，可写成 P(引文匹配｜答对) 与 P(答对｜引文匹配)。二者回答的问题不同。

[引文辅助函数](https://github.com/ai-materials-institute/sci-llm/blob/588d6e931cd9c68e58fdf4f0e311b3c25c948ef4/examples/tc-precedent-search/analyze_citation_quality.py#L154-L166)接受互为子串的 DOI。两个虚构标识 `10.0000/synthetic-aa` 和 `10.0000/synthetic-aab` 在该函数中匹配，严格相等检查则为假。建议先去掉解析器前缀、大小写与外围标点，再比较完整标识。遇到预印本和期刊版，单独记录版本关系。这个单元测试不能估计论文图中实际误匹配的比例。

## 05 本地检验二，数据能支持多细的追溯

读取 [v0.2.1 对应的公开快照](https://huggingface.co/datasets/kilian-group/supercon-extraction/tree/b5e3e12d2354540dfc88d859c2cf105afcfb53f7) 的 `full` 文件。统计单位为展开后的单条属性。空值和去除首尾空格后的空串均不计。1,329 个 `refno` 互不相同，属性数为 31,761。

| 字段 | 非空条数 | 解读 |
|---|---:|---|
| `material_or_system` 与 `property_name` | 各 31,761 | 有材料与属性标识 |
| `value_string` | 31,755 | 有字符串仍需检查数值类型 |
| `value_unit` | 17,411 | 化学式等属性本来可以无单位 |
| `method` | 2,291 | 条件分层前要先核实记录方式 |
| `location.figure_or_table` | 174 | 可以从这些定位信息开始抽查 |
| `conditions.temperature` / `conditions.field` | 101 / 20 | 不能由空字段推定常温或零场 |
| `sample_label` / `category` | 0 / 0 | 此版本中不能用这两个字段直接分组 |

不能把 174 除以 31,761 叫作“证据正确率”。正文测量可能没有图号，同一篇文章也可能多次描述同一个样品。更有意义的做法是先定义哪些属性要求图表定位，逐条到原文核对，再计算应填字段中的通过率。

## 06 让证据进入材料筛选

建议把 `文献版本 → 样品 → 晶相 → 测量 → 数值` 作为连接顺序。每次记录都保留公式原写法、标准化组成、空间群、占位、样品形态、压力、磁场、判据、单位、页码或图号、原始 DOI、检索日期和审阅状态。保留磁化率起始、零电阻和热容跃变各自的温度，最后才选统计口径。

例如 [SrNiO₂ 原始结构文献](https://doi.org/10.1002/zaac.19764260207) 的摘要指向 Cmcm，而 [国际晶体学表](https://it.iucr.org/A/ch2o3v0001/sgtable2o3o063/) 将它列为正交晶系第 63 号。GP‑Tc 正文在同一句中把四方晶系与 CmCm 并列，还讨论了 P4/mmm。这里应该单列“模型实际输入相待核”。把预测的 51.5 K 填进实验栏会把模型输出重新喂给评估流程。

## 07 下一项可检验研究

[AutoSuperCon 预印本](https://arxiv.org/abs/2611.15627) 报告从超过 47,000 篇预印本抽取 20,354 条记录、涵盖 6,793 种超导体。可把它作为待核实的候选索引。不同数据库若引用同一篇文章，不能算成两次独立实验。

拟做一个 60 条的盲核子集。先各选 20 条阳性、明确测量下限和证据不足的记录，按 DOI 与样品去重后隐藏来源系统。两位审阅者独立判定样品是否一致、条件是否完整、数值是否被原图支持。保留分歧和无法取得原文的条目。主指标是来源、样品、判据和数值**同时**通过的比例，另列负例误判和弃答。若分数提升只来自多报几个数字，保留旧检索方案。

复算环境与入口见 [复现手册](../../experiments/README.md)。本次没有发起付费模型调用、重放在线搜索或重评整个 Harbor 模型榜单。

## 08 用一个真实表格核对字段

取[同族研究表 1](https://arxiv.org/abs/2606.26258v1)的 Pd 行。4.2 是汇总的转变温度，单位 K。24 与 19 是两个方向的上临界场，单位 kOe，来自电阻中点随场变化的拟合和零温外推。两者之比约 1.26，表中列作 1.3。另一个容易误录的数字是 50 kOe，它用于估计电子比热系数，不能写进 Tc 栏。

[结构化条件表](../../evidence/family-conditions.json) 将三种材料的测量、方向、外推与图号分开记录。核查这三行属于原文转录，尚未完成第 07 节计划的 60 例双人盲核。
