#let ink = rgb("#102c36")
#let sea = rgb("#006857")
#let clay = rgb("#ac3d23")
#let muted = rgb("#44616b")
#let border = rgb("#c8d7d3")
#let wash = rgb("#ebf2ee")
#let face = ("Arial", "PingFang SC")
#let display = ("Georgia", "Songti SC")
#set document(title: "晶格与证据 · 第二期｜超导预测的排序与分辨率", author: "Jiasheng Fu")
#set text(font: face, size: 11.6pt, lang: "zh", fill: ink)
#set par(leading: 0.65em, justify: true)
#set page(paper: "a4", margin: (top: 21mm, bottom: 20mm, x: 18mm),
  header: context [
    #set text(size: 8pt, fill: sea, weight: "bold")
    晶格与证据　/　LATTICE & EVIDENCE #h(1fr) 材料研究简报　02　　2026.12.31
    #v(3pt)
    #line(length: 100%, stroke: 0.6pt + sea)
  ],
  footer: context [
    #line(length: 100%, stroke: 0.5pt + border)
    #v(2pt)
    #set text(size: 8pt, fill: muted)
    Jiasheng Fu　·　独立研究　/　与 Cornell 和 AI-MI 无隶属关系 #h(1fr) #counter(page).display("01")　/　04
  ])
#let b = json("../evidence/benchmark.json")
#let energy = json("../evidence/pd-energy.json")
#let kp = b.checkpoints.gp21.contrasts.observation
#let decimal(v, n: 2) = {
  let strval = str(calc.round(v, digits: n))
  if not strval.contains(".") { strval += "." }
  strval + "0" * calc.max(0, n - strval.split(".").last().len())
}
#let rate(x) = decimal(100*x, n: 1) + "%"
#let tag(v) = text(size: 9pt, weight: "bold", fill: sea, v)
#let title(v) = block(above: 8pt, below: 11pt)[#text(font: display, weight: "bold", size: 28pt, v)]
#let sub(v) = block(above: 12pt, below: 6pt)[#text(weight: "bold", size: 14pt, fill: ink, v)]
#let lead(v) = block(above: 6pt, below: 10pt)[#set text(size: 12.5pt, fill: muted)
#v]
#let aside(v) = block(width: 100%, fill: wash, inset: (x: 12pt, y: 9pt), above: 10pt, below: 8pt)[#set text(size: 10.8pt)
#v]
#let small(v) = block(above: 6pt, below: 5pt)[#set text(size: 9.6pt,fill:muted)
#v]
#let sources(..links) = block(width: 100%, above: 6pt, below: 0pt)[
  #set text(size: 9.4pt,fill:sea)
  #for (address, body) in links.pos() [#link(address,underline(body)) #h(8pt)]
]
#let metric(value, descr) = block(inset:(x:10pt,y:9pt), width:100%, fill:ink)[
  #text(size:20pt,font:display,fill:rgb("#a4e9d5"))[#value]
  #v(0pt)
  #text(size:8.3pt,fill:white)[#descr]
]
#let sheet(head, rows, size: 10pt) = {
  set text(size:size)
  table(columns: (1fr,) + (auto,) * (head.len()-1), inset:(x:6pt,y:6.5pt),
    stroke:(x:none,y:0.4pt+border), align: (left,) + (right,) * (head.len()-1),
    fill: (_,y)=> if y==0 {ink} else if calc.odd(y) {wash},
    table.header(..head.map(h=>text(weight:"bold",fill:white,h))),
    ..rows.flatten().map(v=>if type(v)==str {text(v)} else {v}))
}
#let gp = "https://doi.org/10.1038/s41563-026-02819-9"
#let family = "https://doi.org/10.1021/acs.chemmater.6c01826"
#let pre = "https://arxiv.org/abs/2606.26258v1"
#let source = "https://github.com/ai-materials-institute/GP-Tc/tree/a71e4b9427f6cdd09b70925c89420c6be538b9fa"
#let fork = "https://github.com/ai-materials-institute/nequix/tree/e997361234f7707e316904057fa1f77a36d2a4fa"

#tag[01　/　超导家族]
#title[排对了顺序，能分清温度吗？]
#lead[PtPb₃Bi 的预测和实测只差 0.05 K。换到同一结构家族的另外三种材料，模型虽把均值排对了，给实测顺序和完全相反顺序的概率却几乎相同。]

#grid(columns:3,gutter:5pt,
  metric("1.50 K","Au、Pd、Rh 的实测跨度"),
  metric("0.0174 K","21 通道回算均值的跨度"),
  metric(decimal(100*kp.p_Au_gt_Pd_gt_Rh)+"%","模型给实测顺序的概率"))
#v(3pt)
#image("../docs/assets/ranking-zh.svg",width:100%)
#small[图 1　圆点表示单晶实验汇总值，方块表示固定权重的回算均值。右侧把同一模型的联合观测分布分成六种互斥的顺序，虚线为六种等可能时的 1/6。保留额外小数位是为了看清排序。]

#v(4pt)
#sub[第一名和第二名只差 0.000276 K]
实验中，Au、Pd、Rh 三种材料分别在 4.9、4.2 和 3.4 K 转变。四通道回归器给出的顺序是 Rh、Au、Pd。改用包含 21 个二阶通道的另一套公开权重，顺序变成 Au、Pd、Rh。Pt 是最初的线索，未计入这三种材料的排名。

#aside[在 21 通道模型中，Au 与 Pd 温差的预测标准差为 11.856 K，差值为正的概率约为 50.001%。实测顺序占 19.13%，反序占 19.06%。排实验优先级时，先问两种样品的预期温差能否被分辨。]

联合概率取决于相关性。计算 Au−Pd、Pd−Rh 两个温差同时大于零的概率时，Pd 出现了两次。把这两个事件当作独立事件相乘会丢失协方差信息。

#small[推断范围　这些概率来自固定高斯过程的联合分布，包含独立观测噪声。温度是已知实验结果，分析属于回顾性比较。没有对新材料做低温测量。]
#v(1fr)
#sources((gp,[PtPb₃Bi 原始研究]),(family,[同族实验]),(source,[GP‑Tc 代码快照]))

#pagebreak()
#tag[02　/　同一批测试记录]
#title[误差下降，区间却变宽了]
#lead[在同一批 865 条记录上，21 通道模型多覆盖了 87 个测量值。代价是平均区间全宽增加了 6.06 K。低温组最能说明为什么还要检查区间评分。]
#let all = b.groups.all
#let methods = (("median","训练集温度中位数"), ("mean4","GP4 常数均值"),("mean21","GP21 常数均值"), ("composition5","组成近邻"), ("kernel5","GP4 核近邻"), ("gp4","GP4 · 四通道"), ("gp21","GP21 · 二十一通道"))
#sheet(("方法","逐行 MAE / K","按集合等权 / K","R²","三例 MAE / K"),
  methods.map(pair=>{
    let key=pair.first()
    let m=all.metrics.at(key)
    (pair.last(),decimal(m.mae_K,n:3),decimal(m.macro_mae_K,n:3),decimal(m.r2,n:3),decimal(b.family.at(key).followup_mae_K,n:3))
  }))
#small[表 1　每条记录的真实转变温度都大于零。组成近邻用元素原子分数的绝对差之和，核近邻用四通道模型的相似度。两者取最近五条训练标签的均值，边界并列全部纳入。末列只含 Au、Pd、Rh。]

#sub[同一行配对，再按元素集合重采样]
GP21 在 466 条记录上降低了绝对误差，在其余 399 条上增大了误差。每次有放回地抽取 557 个元素集合，保留每组内全部配对，重复 4,000 次。GP21 减 GP4 的 MAE 差为 −0.358 K，重采样分布的中间 95% 为 −0.565 到 −0.152 K。这里没有计入历史选样和模型选择的偏差。

#v(3pt)
#sub[名义覆盖率固定为 95%]
#let subsets = (("all","全部"),("low4","GP4 ≤ 10 K"),("high4","GP4 > 10 K"),("unseen","训练未见元素集合"))
#sheet(("测试分组","记录数","GP4 覆盖率","GP21 覆盖率","平均全宽 / K","评分 / K"),
  subsets.map(pair=>{
    let s=b.groups.at(pair.first())
    let a=s.metrics.gp4.intervals.at("95")
    let c=s.metrics.gp21.intervals.at("95")
    let delta(v)=decimal(a.at(v))+" → "+decimal(c.at(v))
    (pair.last(),str(s.n),rate(a.hits/s.n),rate(c.hits/s.n),delta("width_K"),delta("score_K"))
  }),size:9.3pt)
#small[表 2　箭头方向均为 GP4 到 GP21。前两个温度组按 GP4 预测划定。最后一行可与任一温度组重叠。]
#aside[评分等于全宽加上落在区间外的距离的 40 倍，越低越好。在 GP4 预测不超过 10 K 的 485 条数据中，多覆盖 27 条，评分却从 20.98 K 升至 23.95 K。]
#small[两套模型都保留 11 个对称性分量，核参数、噪声和常数随权重变化。上述差异不能完全归因于增加通道。独立求解与上游存档的逐行偏差仍待解释。]
#v(1fr)
#sources((source,[模型与特征]),("https://doi.org/10.1038/s41597-023-02721-y",[3DSC 数据说明]),("https://arxiv.org/abs/2107.07511v6",[区间校准背景]))
#pagebreak()
#let d = json("../evidence/pd-summary.json")
#let p = json("../evidence/pd-predictions.json")
#let pair = d.largest_mp1_contrast_same_gp_inputs
#let id(m) = {
  let raw = upper(str(m,base:16))
  "0" * (4-raw.len()) + raw
}
#let pred(key, profile, j) = p.models.at(key).predictions.at(p.profiles.at(profile).at(j))
#tag[03　/　晶体排布]
#title[换一对原子，哪些信息会消失？]
#lead[单晶衍射很难逐位点区分铅和铋。把 16 个混占位置分给 8 个 Pb 和 8 个 Bi，固定其余 4 个 Pd 和晶胞，可以直接检查模型看得见哪些差别。]

#image("../docs/assets/ordering-zh.svg",width:100%)
#small[图 2　左右两组分别是排布 #id(pair.masks.first()) 和 #id(pair.masks.last())。每组按分数坐标分两层，a 向右、b 向上。蓝灰圆点为 Pb，橙色圆点为 Bi，绿色方块为 Pd。母相的对称操作无法把两种排布重合。]

#sub[从 12,870 种排布到 1,674 个代表]
把能通过母相对称操作重合的排布归为同一类，共得到 1,674 类。再对每类的代表比较回归器和分类器的输入，合计只有 #d.joint_input_classes_among_reps 组不同输入。图 2 选出三套输入都相同、MP-1 势模型能量差最大的一对。这样选取是为了展示差异，不能说明这种情形普遍存在。

#let stats3(row) = decimal(row.min,n:3)+" / "+decimal(row.median,n:3)+" / "+decimal(row.max,n:3)
#sheet(("更新的特征","GP4 / K","GP21 / K","分类达标数"),
  (("hist_only","只换直方图"), ("sym_only","只换对称性"), ("both","两者同时更新")).map(v=>{
    let key=v.first()
    (v.last(),stats3(d.model.gp4.at(key)),stats3(d.model.gp21.at(key)),str(d.model.classifier.at(key).passes))
  }),size:9.1pt)
#small[表 3　每个标记排布等权。温度依次为最小值、中位数、最大值。未更新的特征取自精修平均结构。达标数按分类分数 ≥ 0.750 统计，分母为 12,870。]
#aside[直方图更新后，把对称性从平均结构的向量换成每种排布自己的向量，共有 #d.model.classifier.crossings_when_restoring_symmetry 种排布改变了阈值判断。输入对照不一定对应可实现的晶体。]
#v(1fr)
#sources((pre,[坐标表 S1 与 S2]),("https://doi.org/10.1080/27660400.2024.2384822",[晶体对称性搜索]),(fork,[Nequix 分叉]))

#pagebreak()
#tag[04　/　计算复核]
#title[坐标变化不到千分之一埃]
#lead[同一个固定晶胞弛豫结果，CIF 读取程序把接近 2/3 的分数坐标自动取整。在严格容差下，它改变了一次空间群判定，也改变了模型输入。]

#let warning(mask) = p.roundtrip.find(w=>w.mask==mask)
#let compare(row) = {
  let start = row.preserved_profile
  let end = row.default_profile
  let sg(j) = str(p.profiles.at(j).first())
  let t(j)=decimal(pred("gp4",j,3),n:4)
  (id(row.mask), decimal(row.max_shift_A,n:6), sg(start)+" → "+sg(end),t(start)+" → "+t(end))
}
#sheet(("结构编号","坐标偏移 / Å","空间群号","GP4 / K"), (compare(warning(59201)),compare(warning(26823))))
#small[表 4　箭头从保留原始坐标指向默认解析结果。两组都来自未联合训练的 PFT 模型。主结果保留原坐标。]
#aside[在 E741 中，位点 13 的分数坐标 y 从 0.66662357 变为 2/3，其他方向几乎不动。在 0.00001 Å 容差下，两套二阶直方图未变，对称性向量却不同。GP21 的预测也从 3.7270 K 变到 4.0991 K。在 0.001 Å 容差下，两条路径都得到第 38 号空间群。这种数值差异不能用作相变证据。]

#sub[三个势模型会选同一个最低点吗？]
#let checkpoints=("MP-1","MP-1 PFT","PFT 无联合训练")
#sheet(("权重","最低能编号","跨度 / meV 每原子","弛豫能量变化中位数","跨阈值"),
  range(0,3).map(i=>{
    let key=energy.models.at(i)
    let ck=energy.checks.at(key)
    let result=d.relaxation.at(key)
    (checkpoints.at(i),id(ck.lowest_mask),decimal(ck.spread_meV_atom,n:3),decimal(result.delta_meV_atom.median,n:3),str(result.cut_crossings)+" / 14")
  }),size:9pt)
#small[表 5　前两列结果取自每套势模型的 1,674 个代表构型。能量变化为弛豫后减弛豫前，单位 meV/原子。最后一列统计同时更新两类特征后，分类分数跨过 0.750 的次数。]

每套权重用同样的 14 个起点，固定晶格，采用 BFGS 优化。42 次末态的最大原子力都小于 0.015 eV/Å。这说明达到了停止条件。短程占位、声子稳定性、温度和其他竞争相仍需独立证据。

#sub[同一个晶胞，平移后再算一次]
在周期边界上，分数高度 0.99999998 与 0.00000002 只相差 0.00000004。原代码把两个坐标分别取模后直接相减，可能漏掉本应固定某个位点的对称操作。将 42 个末态逐一整体平移后，原提取器都得到与最近周期像对照相同的位点向量。

#aside[对 MP-1 的 14 组弛豫，GP21 预测变化绝对值的中位数为 1.52397 K。保持弛豫坐标和直方图不动，只将查询端的位点比较改为最近周期像，中位数为 0.00126 K。这说明直接把变化归给晶体弛豫会误导读者。]

#sub[如何复核这组结果]
在配套网页中打开「原子排布」，输入表 4 的编号，查看该构型弛豫前的位点，再展开弛豫对照。在「位点对称性比较」中切换原代码与最近周期像。CIF 取整的两条记录见 pd-predictions.json 的 roundtrip 字段。
#small[证据范围　实验温度来自原论文。枚举、模型对照、固定晶胞弛豫与解析器复核均为本站计算。本期没有重新训练模型，也没有进行第一性原理或低温实验。]
#v(1fr)
#sources((fork,[固定权重]),("https://doi.org/10.1088/1361-648X/aa680e",[ASE 原子模拟环境]),("https://doi.org/10.1016/j.commatsci.2012.10.028",[pymatgen 结构分析]))
