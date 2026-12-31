'use strict';

function familyChart(key, contrast) {
  const map = $('#temperature-map');
  map.replaceChildren();
  const position = v => (v - 2.5) * 40;
  for (const symbol of contrast.order) {
    const measured = data.measured_K[symbol];
    const mean = data.family[key].values_K[symbol];
    const row = el('div', 'temp-row');
    const track = el('div', 'temp-track');
    const range = el('i', 'temp-diff');
    range.style.left = position(Math.min(mean, measured)) + '%';
    range.style.width = Math.abs(position(measured) - position(mean)) + '%';
    track.append(range);
    for (const [v, marker, digits] of [[mean, 'square', 6], [measured, 'point', 1]]) {
      const dot = el('span', marker, v.toFixed(digits));
      dot.style.left = position(v) + '%';
      dot.setAttribute('aria-label', (marker === 'point' ? tr('实测', 'Measured') : tr('回算', 'Calculated')) + ' ' + v.toFixed(digits) + ' K');
      track.append(dot);
    }
    row.append(el('b', '', symbol), track);
    map.append(row);
  }
  const axis = el('div', 'temp-axis');
  for (let t=2.5; t<=5; t+=0.5) axis.append(el('span', '', t.toFixed(1)));
  map.append(axis);
}

function orderChart(contrast) {
  const chart = $('#orders');
  chart.replaceChildren();
  for (const [order, p] of Object.entries(contrast.order_probabilities)) {
    const measured = order === 'Au>Pd>Rh';
    const row = el('div', 'order-row' + (measured ? ' observed' : ''));
    const line = el('span', 'order-track');
    const fill = el('i');
    // Horizontal scale runs to 25 percent. The marker is at one sixth.
    fill.style.width = p * 400 + '%';
    line.append(fill);
    row.append(el('span', '', (measured ? '◆ ' : '') + order.replaceAll('>', ' > ')), line, el('b', '', pct(p,2)));
    chart.append(row);
  }
}

function drawRank() {
  const key = $('#rank-model').value, kind = $('#distribution').value;
  const d = data.checkpoints[key].contrasts[kind];
  familyChart(key, d);
  orderChart(d);
  const p = d.order_probabilities['Au>Pd>Rh'], rev = d.order_probabilities['Rh>Pd>Au'];
  const diff = d.pairs['Au-Pd'], gap = diff.delta_K.toFixed(6);
  $('#rank-summary').textContent = tr(
    key.toUpperCase() + ' 给出的 Au−Pd 温差为 ' + gap + ' K，高于零的概率为 ' + pct(diff.p_positive,3) + '。实测顺序的概率为 ' + pct(p,2) + '，反向顺序为 ' + pct(rev,2) + '。',
    key.toUpperCase() + ' gives Au−Pd = ' + gap + ' K with ' + pct(diff.p_positive,3) + ' probability of a positive difference. The measured order gets ' + pct(p,2) + ' and its reverse ' + pct(rev,2) + '.'
  );
  const cov = $('#covariance');
  cov.replaceChildren();
  for (const id of ['differences', 'matrix']) {
    const box = el('div'); box.id = id; cov.append(box);
  }
  table('#differences', tr('两两比较', 'Pairwise contrasts'),
    [tr('温差','Difference'), tr('均值','Mean')+' / K', tr('标准差','SD')+' / K', 'P(Δ > 0)'],
    Object.entries(d.pairs).map(([pair, v]) => [pair, v.delta_K.toFixed(6), v.sd_delta_K.toFixed(3), pct(v.p_positive,3)]));
  table('#matrix', tr('协方差矩阵','Covariance matrix'),
    [tr('协方差','Covariance')+' / K²', ...d.order],
    d.covariance_K2.map((row,i) => [d.order[i], ...row.map(x => x.toFixed(4))]));
}

const methods = {
  median: tr('训练中位数', 'Training median'),
  mean4: tr('GP4 常数', 'GP4 constant'),
  mean21: tr('GP21 常数', 'GP21 constant'),
  composition5: tr('组成近邻', 'Composition neighbors'),
  kernel5: tr('GP4 核近邻', 'GP4 kernel neighbors'),
  gp4:'GP4', gp21:'GP21'
};

function drawTest() {
  const slice = data.groups[$('#test-slice').value], level = $('#level').value;
  const paired = slice.paired_21_minus_4;
  const range = paired.delta_percentiles_K.map(v => v.toFixed(3)).join(', ');
  $('#test-caption').textContent = tr(
    slice.n + ' 条记录，' + slice.systems + ' 个元素集合。GP21 在 ' + paired.pairs_lower_abs + ' 条上误差更低。MAE 差（21−4）为 ' + paired.delta_mae_K.toFixed(3) + ' K，分组重采样的中间 95% 为 [' + range + '] K。',
    slice.n + ' rows across ' + slice.systems + ' element sets. GP21 has lower error on ' + paired.pairs_lower_abs + ' rows. MAE difference (21−4) is ' + paired.delta_mae_K.toFixed(3) + ' K. Middle 95% of grouped resamples [' + range + '] K.'
  );
  const bands = $('#bands');
  bands.replaceChildren();
  for (const model of ['gp4','gp21']) {
    const v = slice.metrics[model].intervals[level];
    const band = el('div','band');
    const track = el('div','interval-bar'), fill = el('i'), marker = el('b');
    fill.style.width = pct(v.hits / slice.n,5);
    marker.style.left = level + '%';
    track.append(fill,marker);
    band.append(el('b','',model.toUpperCase()),el('strong','',pct(v.hits/slice.n)),track,
      el('span','',v.hits+' / '+slice.n),
      el('span','',tr('全宽 ','Width ')+v.width_K.toFixed(2)+' K'),
      el('span','',tr('评分 ','Score ')+v.score_K.toFixed(2)+' K'));
    bands.append(band);
  }
  table('#test-metrics', tr('七种预测方法的对照', 'Seven methods on identical rows'),
    [tr('方法','Method'),'MAE / K',tr('按集合等权 / K','System-balanced / K'), 'R²', tr('同族三例 MAE / K','Follow-up MAE / K')],
    Object.entries(methods).map(([k,label]) => {
      const m = slice.metrics[k];
      return [label,...[m.mae_K, m.macro_mae_K, m.r2, data.family[k].followup_mae_K].map(v => v.toFixed(3))];
    }));
}

function exportTest() {
  const name = $('#test-slice').value, s = data.groups[name], level = $('#level').value;
  const header = ['subset','rows','element_sets','method','mae_K','macro_mae_K','r2','followup_mae_K',
    'nominal_pct','covered','width_K','score_K','Pt_K','Au_K','Pd_K','Rh_K'];
  const rows = Object.keys(methods).map(k => {
    const m = s.metrics[k], f = data.family[k], interval = m.intervals?.[level];
    return [name,s.n,s.systems,k,m.mae_K,m.macro_mae_K,m.r2,f.followup_mae_K,interval ? level : '',
      interval?.hits,interval?.width_K,interval?.score_K,...['Pt','Au','Pd','Rh'].map(x=>f.values_K[x])];
  });
  csv('GP-Tc-'+name+'-'+level+'.csv', [header,...rows]);
}

for (const control of viewFields) {
  control.addEventListener('change', () => {
    if (['distribution', 'rank-model'].includes(control.id)) drawRank();
    else drawTest();
    updateView();
  });
}
$('#csv').addEventListener('click',exportTest);
drawRank();
drawTest();
updateView();
