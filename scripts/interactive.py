"""Static controls for two cross-project studies. Data and reports work from file://."""

from html import escape as esc

LABS = ("ordering", "benchmark")


def options(items):
    return "".join(f'<option value="{esc(str(k))}">{esc(v)}</option>' for k, v in items)


def banner(key, title, tx):
    pages = [
        ("ordering", tx("01　原子排布", "01　Site ordering")),
        ("benchmark", tx("02　模型对照", "02　Model comparison")),
    ]
    tabs = "".join(
        f'<a href="{name}.html"'
        + (' aria-current="page"' if name == key else "")
        + f">{label}</a>"
        for name, label in pages
    )
    hint = (
        tx(
            "保持 Pd₄Pb₈Bi₈ 的组成和晶胞不变，交换两个位点，观察模型给出的温度、分类分数与能量。",
            "Keep the Pd₄Pb₈Bi₈ cell and composition fixed. Swap two sites and inspect temperature, classifier score and energy.",
        )
        if key == "ordering"
        else tx(
            "在同一组实测温度上切换模型，比较六种排序的概率，再回到 865 条测试记录检查预测区间。",
            "Compare all six rankings against the same measurements, then examine intervals on 865 held-out records.",
        )
    )
    return f"""<div class="wrap study-head">
      <div class="study-tabs"><nav aria-label="{tx("实验切换", "Studies")}">{tabs}</nav>
      <a class="smallink" href="#report">{tx("方法与结果 ↓", "Methods & results ↓")}</a></div>
      <h1>{esc(title)}</h1><p>{hint}</p>
      <noscript><p>{tx("启用 JavaScript 可操作实验。下方完整文章和数据链接可直接阅读。", "Enable JavaScript for the controls. The report and evidence links below remain available.")}</p></noscript>
    </div>"""


def exports(tx, extra=""):
    return f"""<div class="downloads">{extra}
      <button id="csv">{tx("导出 CSV", "Export CSV")}</button>
      <button id="share">{tx("复制当前链接", "Copy view link")}</button>
      <span id="export-status" role="status"></span></div>"""


def benchmark(tx):
    groups = [
        ("all", tx("全部 865 条", "All 865 rows")),
        ("seen", tx("训练中见过的元素集合", "Seen element sets")),
        ("unseen", tx("训练中未见的元素集合", "Unseen element sets")),
        ("high4", tx("按 GP4 预测 >10 K", "GP4 predicts >10 K")),
        ("low4", tx("按 GP4 预测 ≤10 K", "GP4 predicts ≤10 K")),
        ("high21", tx("按 GP21 预测 >10 K", "GP21 predicts >10 K")),
        ("low21", tx("按 GP21 预测 ≤10 K", "GP21 predicts ≤10 K")),
    ]
    return f"""<div class="wrap enhanced workbench">
    <section class="rank-panel" aria-labelledby="rank-title">
      <div class="rail"><h2 id="rank-title">{tx("三种材料，六种顺序", "Three crystals, six orders")}</h2>
        <div class="inline-controls">
          <label>{tx("回归器", "Regressor")}<select id="rank-model">
            <option value="gp21">GP21</option><option value="gp4">GP4</option></select></label>
          <label>{tx("预测对象", "Target")}<select id="distribution">
            <option value="observation">{tx("观测值，含噪声", "Observation with noise")}</option>
            <option value="latent">{tx("潜函数", "Latent function")}</option></select></label>
        </div>
      </div>
      <div class="rank-layout">
        <div><div class="scale-title">{tx("转变温度", "Transition temperature")} · K</div>
          <div id="temperature-map"></div>
          <div class="plot-key"><span class="point">{tx("实验", "Measured")}</span><span class="square">{tx("回算均值", "Reconstructed mean")}</span></div>
        </div>
        <div><div class="scale-title">{tx("联合分布中的排序概率", "Ranking probability")} · %</div>
          <div id="orders"></div><p class="micro">{tx("◆ 标出实测顺序。虚线为六种顺序等概率时的 1/6。", "◆ marks the observed order. The dashed line shows 1/6 for equal probabilities.")}</p></div>
      </div>
      <div id="rank-summary" class="insight" role="status"></div>
      <details class="support"><summary>{tx("查看三组温差与协方差矩阵", "See pair differences and the covariance matrix")}</summary><div id="covariance"></div></details>
    </section>
    <section class="compare-panel" aria-labelledby="test-title">
      <div class="rail"><h2 id="test-title">{tx("测试集上的误差与区间", "Errors and intervals on the test split")}</h2>
      <div class="inline-controls">
        <label>{tx("固定样本", "Fixed subset")}<select id="test-slice">{options(groups)}</select></label>
        <label>{tx("名义覆盖", "Nominal level")}<select id="level">{options([(v, str(v) + "%") for v in [95, 50, 68, 80, 90, 99]])}</select></label>
      </div></div>
      <div id="test-caption" class="test-caption" role="status"></div>
      <div class="bands" id="bands"></div>
      <p class="micro">{tx("竖线标记名义覆盖率。评分同时惩罚区间过宽和漏覆盖，越小越好。", "The marker is the nominal level. Lower interval scores reward narrower intervals and penalize misses.")}</p>
      <div id="test-metrics"></div>
      <p class="micro">{tx("前五项是对照。两套回归器都保留 11 个对称性分量。最后一列只用 Au、Pd、Rh，不随测试分组改变。", "The first five methods are controls. Both regressors retain 11 symmetry features. The final column always refers to Au, Pd and Rh.")}</p>
      {exports(tx)}
    </section></div>"""


def ordering(tx):
    layers = "".join(
        f"""<div class="plane"><div class="plane-label"><b>{label}</b><span>a →　b ↑</span></div>
    <div class="tile"><div class="lattice" id="layer-{num}" role="group" aria-label="{tx("分数高度", "Fractional height")} {label}"></div></div></div>"""
        for num, label in enumerate(["z = 0", "z = ½"])
    )
    return f"""<div class="wrap enhanced workbench">
    <section class="pd-panel" aria-labelledby="cell-title">
      <div class="rail">
        <h2 id="cell-title">PdPb₂Bi₂ <span id="cell-id"></span></h2>
        <div class="presets"><label class="only-sr" for="preset">{tx("选择排布", "Choose an ordering")}</label><select id="preset"></select>
        <button id="shuffle">{tx("随机排布", "Shuffle")}</button>
        <button id="undo" disabled>{tx("撤销", "Undo")}</button></div>
      </div>
      <div class="pd-layout">
        <div class="cell-view">
          <div class="planes">{layers}</div>
          <div class="atom-legend"><span>Pd × 4</span><span>Pb × 8</span><span>Bi × 8</span></div>
          <p id="swap-hint" role="status"></p>
        </div>
        <div class="readout">
          <div class="readout-title"><span>{tx("当前排布", "Selected ordering")}</span><b id="cell-group"></b></div>
          <div id="outputs" aria-live="polite"></div>
          <div class="ablation"><label for="block">{tx("更新的模型输入", "Inputs to update")}</label>
            <select id="block">{options([("0", tx("直方图和对称性", "Histograms and symmetry")), ("1", tx("只改直方图", "Histograms only")), ("2", tx("只改对称性", "Symmetry only"))])}</select>
            <p id="block-note" class="micro"></p>
          </div>
        </div>
      </div>
      <div class="id-row">
        <form id="jump"><label for="mask">{tx("排布编号", "Ordering ID")}</label><input autocomplete="off" spellcheck="false" type="text" maxlength="4" id="mask" required><button>{tx("载入", "Load")}</button></form>
        <span id="mask-note" class="micro" role="status">{tx("四位十六进制数，每一位二进制标记一个位点。", "Four hexadecimal digits, one bit per site.")}</span>
      </div>
      {exports(tx, '<button id="cif">' + tx("下载当前 CIF", "Download CIF") + "</button>")}
    </section>
    <section class="population" aria-labelledby="dist-title">
      <div class="rail"><h2 id="dist-title">{tx("这次排布在什么位置？", "Where does this ordering fall?")}</h2>
        <div class="inline-controls">
          <label>{tx("横轴", "Horizontal axis")}<select id="metric">
            <option value="gp4">GP4 · K</option><option value="gp21">GP21 · K</option><option value="classifier">{tx("分类分数", "Classifier score")}</option>
          </select></label>
          <label>{tx("计数方式", "Weighting")}<select id="weight">
            <option value="assignments">{tx("每种排布等权", "Equal per assignment")}</option>
            <option value="orbits">{tx("每类取一个代表", "One per orbit")}</option>
          </select></label>
        </div>
      </div>
      <div class="distribution-layout"><div><div id="histogram"></div>
      <p id="hist-caption" class="micro"></p></div>
      <div class="cut-control"><label for="cutoff">{tx("分类阈值", "Classifier cutoff")} <output id="cut-value" for="cutoff">0.750</output></label>
      <input type="range" id="cutoff" min="0.65" max="0.85" step="0.001" value="0.75">
      <div id="pass-summary" role="status"></div>
      <button id="restore-cut">{tx("恢复 0.750", "Reset to 0.750")}</button></div></div>
      <p class="micro">{tx("计数只覆盖固定坐标、8 个 Pb 与 8 个 Bi 的周期排布。没有对真实样品的构型概率作假设。", "Counts cover periodic 8 Pb / 8 Bi assignments at fixed coordinates. The distribution makes no claim about their abundance in a sample.")}</p>
    </section>
    <section class="energy-panel" aria-labelledby="energy-title">
      <div class="rail"><h2 id="energy-title">{tx("同一个输入，能量也相同吗？", "Can identical GP inputs hide different energies?")}</h2></div>
      <p id="energy-explain"></p>
      <div id="energy-compare"></div>
      <div class="pair-buttons"><button id="match-a"></button><button id="match-b"></button></div>
      <p class="micro">{tx("每列以相应权重下 1,674 个代表构型的最低单点能为零。此处不弛豫，也不按能量加权。", "Each checkpoint uses its own lowest single-point energy across 1,674 representatives as zero. These cells are unrelaxed and receive no energy weighting.")}</p>
      <details class="support" id="boundary"><summary>{tx("比较 14 组弛豫前后结果", "Compare 14 fixed-cell relaxations")}</summary>
        <div class="inline-controls"><label>{tx("权重", "Checkpoint")}<select id="relax-model">
          <option value="0">MP-1</option><option value="1">MP-1 PFT</option><option value="2">{tx("PFT 无联合训练", "PFT without co-training")}</option>
        </select></label>
        <label>{tx("位点对称性比较", "Site comparison")}<select id="image-method">
          <option value="direct">{tx("原代码逐分量比较", "Original rule")}</option>
          <option value="periodic">{tx("最近周期像对照", "Nearest periodic image")}</option>
        </select></label></div>
        <div id="relax-result" class="insight" role="status"></div>
        <p class="micro">{tx("对照只改变位点匹配方式，几何、直方图和权重均不变。", "Only site matching changes. Geometry, histograms and weights stay fixed.")} <a href="#s07">{tx("为什么会变化？", "Why does this matter?")}</a></p>
        <div id="relaxations"></div>
        <p class="micro">{tx("选择编号可载入弛豫前的排布。对照表使用直方图和对称性共同更新的结果。", "Select an ID to load the starting arrangement. Both feature blocks are updated in this table.")}</p>
      </details>
    </section></div>"""
