'use strict';

const {cell, gp, energy, summary} = data;
const predictions = ['gp4', 'gp21', 'classifier'];
const modelNames = ['MP-1', 'MP-1 PFT', tr('PFT 无联合训练', 'PFT without co-training')];
const pair = summary.largest_mp1_contrast_same_gp_inputs;
const hex = m => m.toString(16).toUpperCase().padStart(4, '0');
const symbolAt = (m, i) => i >= 16 ? 'Pd' : (m & (1 << i)) ? 'Bi' : 'Pb';
const number = n => n.toLocaleString('en-US');
const readings = new Map(energy.rows.map(row => [row[0], row]));
const representatives = gp.representatives.map(row => row[0]);
const lookup = new Map();

for (const [rep, id] of gp.representatives) {
  for (const op of cell.permutations) {
    let m = 0;
    op.forEach((j, i) => { if (rep & (1 << i)) m |= 1 << j; });
    lookup.set(m, {id: gp.exceptions[m] ?? id, rep});
  }
}
const masks = Array.from(lookup.keys()).sort((a,b)=>a-b);
if (masks.length !== cell.n_assignments) throw new Error('Incomplete Pd orbit table.');

function prediction(id, model, block) {
  const col = 3 + 3 * predictions.indexOf(model) + block;
  return gp.models[model].predictions[gp.profiles[id][col]];
}
function scoreFor(m, model, block) {
  return prediction(lookup.get(m).id, model, block);
}
function parseMask(s) {
  return /^[\da-f]{4}$/i.test(s) && lookup.has(parseInt(s,16)) ? parseInt(s,16) : null;
}

let current = parseMask(initial.get('id') || '') ?? gp.original_draws[0];
let selectedSite = null;
let candidates = [];
const undo = [];
const atomNodes = [];
const block = () => Number($('#block').value);
const cutoff = () => Number($('#cutoff').value);
const population = () => $('#weight').value === 'orbits' ? representatives : masks;

function setupPresets() {
  const select = $('#preset');
  const choices = [
    [null, tr('自定义排布', 'Custom arrangement')],
    [pair.masks[0], tr('对照 A', 'Matched A')],
    [pair.masks[1], tr('对照 B', 'Matched B')],
    [summary.model.gp4.both.min_mask, tr('GP4 最低均值', 'Lowest GP4 mean')],
    [summary.model.gp4.both.max_mask, tr('GP4 最高均值', 'Highest GP4 mean')],
    [summary.model.gp21.both.min_mask, tr('GP21 最低均值', 'Lowest GP21 mean')],
    [summary.model.gp21.both.max_mask, tr('GP21 最高均值', 'Highest GP21 mean')],
    [energy.checks[energy.models[0]].lowest_mask, tr('MP-1 最低单点能', 'Lowest MP-1 energy')],
    [255, tr('保留母相对称性 I', 'Parent symmetry I')],
    [65280, tr('保留母相对称性 II', 'Parent symmetry II')],
    ...gp.original_draws.map((m,i)=>[m, tr('原始抽样 ', 'Original draw ') + (i+1)])
  ];
  for (const [m,label] of choices) {
    const option = el('option','',label + (m ? ' · ' + hex(m) : ''));
    option.value = m ?? '';
    option.disabled = !m;
    select.append(option);
  }
  select.addEventListener('change',()=>choose(Number(select.value)));
}

function setupCell() {
  cell.fractional.forEach(([x,y,z],i)=>{
    const fixed = i>=16;
    const n = el(fixed ? 'span' : 'button', 'atom');
    n.style.left = x*100 + '%';
    n.style.top = (1-y)*100 + '%';
    if (!fixed) {
      n.type = 'button';
      n.addEventListener('click',()=>toggleSite(i));
    }
    $('#layer-'+Math.round(z*2)).append(n);
    atomNodes.push(n);
  });
}

function toggleSite(i) {
  if (selectedSite === i) selectedSite = null;
  else if (selectedSite === null || symbolAt(current,i) === symbolAt(current,selectedSite)) selectedSite = i;
  else {
    const a = selectedSite;
    choose(current ^ (1 << i) ^ (1 << a));
    $('#swap-hint').textContent = tr('已交换位点 '+(a+1)+' 和 '+(i+1)+'。可继续交换或撤销。','Swapped sites '+(a+1)+' and '+(i+1)+'. Swap again or undo.');
    return;
  }
  drawAtoms();
}

function drawAtoms() {
  atomNodes.forEach((n,i)=>{
    const symbol = symbolAt(current,i);
    const site = cell.fractional[i].map(x=>x.toFixed(5)).join(', ');
    n.className = 'atom atom-' + symbol;
    n.textContent = symbol;
    n.title = tr('位点 ', 'Site ') + (i+1) + ' · ' + symbol + ' (' + site + ')';
    if (i<16) {
      n.setAttribute('aria-label', symbol + ' · ' + tr('位点 ', 'site ') + (i+1));
      n.setAttribute('aria-pressed',String(i === selectedSite));
    }
  });
  const hint = $('#swap-hint');
  if (selectedSite === null) {
    hint.textContent = tr('选一个 Pb 和一个 Bi 交换位置。方形 Pd 位点固定。','Select one Pb and one Bi to swap them. Square Pd sites stay fixed.');
  } else {
    const selected = symbolAt(current,selectedSite);
    const other = selected === 'Bi' ? 'Pb' : 'Bi';
    hint.textContent = tr('已选 '+selected+'（位点 '+(selectedSite+1)+'），再选一个 '+other+'。按 Esc 取消。',
      selected+' selected at site '+(selectedSite+1)+'. Choose a '+other+' site. Esc cancels.');
  }
}

function choose(m, record=true) {
  if (!lookup.has(m)) return;
  if (record && m !== current) {
    undo.push(current);
    if (undo.length>100) undo.shift();
  }
  current = m;
  selectedSite = null;
  $('#mask-note').textContent = tr('按位点 1 至 16，从最低位起读，1 代表 Bi。', 'Read sites 1–16 from the least significant bit. A 1 marks Bi.');
  $('#mask').removeAttribute('aria-invalid');
  drawAtoms();
  drawValues();
  drawPopulation();
  drawEnergy();
  updateView({id:hex(m)});
}

function drawValues() {
  const {id,rep} = lookup.get(current);
  const active = gp.profiles[id], values = $('#outputs'), e = readings.get(rep);
  $('#cell-id').textContent = '#' + hex(current);
  $('#mask').value = hex(current);
  $('#cell-group').textContent = tr('空间群 ', 'SG ') + active[0] + ' · ' + tr('等价排布 ×','Orbit ×') + e[1];
  $('#undo').disabled = !undo.length;
  const presets = $('#preset');
  presets.value = [...presets.options].some(o=>Number(o.value)===current) ? current : '';
  values.replaceChildren();
  const head = el('div','readout-row readout-labels');
  head.append(el('span','',''),el('span','',tr('当前','Current')),el('span','',tr('平均占位','Mixed sites')));
  values.append(head);
  const label = ['GP4 / K','GP21 / K', tr('分类分数','Class score')];
  predictions.forEach((model,i)=>{
    const row = el('div','readout-row');
    const a = prediction(id,model,block()), b = prediction(gp.mixed,model,0);
    row.append(el('span','',label[i]),el('strong','',a.toFixed(4)),el('span','',b.toFixed(4)));
    values.append(row);
  });
  const line = el('div','single-energy');
  line.append(el('span','',tr('MP-1 相对能','MP-1 relative energy')),el('b','',e[2].toFixed(3)+tr(' meV/原子',' meV/atom')));
  values.append(line);
  $('#block-note').textContent = [
    tr('按所选排布重算两类特征。平均占位列取自论文精修模型。','Both inputs follow the selected sites. The reference uses the mixed refinement.'),
    tr('对称性固定为平均占位特征，只替换直方图。这是输入对照。','Symmetry stays at the mixed-site reference. Only histograms change. This is a feature control.'),
    tr('直方图固定为平均占位特征，只替换对称性。这是输入对照。','Histograms stay at the mixed-site reference. Only symmetry changes. This is a feature control.')
  ][block()];
}

function showCutoff() {
  const value = cutoff();
  const passed = candidates.filter(m => scoreFor(m,'classifier',block()) >= value).length;
  const state = scoreFor(current,'classifier',block()) >= value;
  $('#cut-value').textContent = value.toFixed(3);
  const lead = tr('当前'+(state?'达到':'未达到')+'阈值。',state?'Current score meets the cutoff.':'Current score falls below the cutoff.');
  $('#pass-summary').replaceChildren(el('b','',number(passed)+' / '+number(candidates.length)), el('span','',pct(passed/candidates.length,2)+tr(' 达标。',' qualify. ')+lead));
}

function drawPopulation() {
  const model = $('#metric').value;
  candidates = population();
  const values = candidates.map(m=>scoreFor(m,model,block()));
  const lo = Math.min(...values), hi = Math.max(...values);
  const selected = scoreFor(current,model,block());
  const n = hi>lo ? 18 : 1;
  const bin = v=>Math.min(n-1,Math.max(0,Math.floor((v-lo)/(hi-lo||1)*n)));
  const bins = Array.from({length:n},()=>[]);
  values.forEach((v,i)=>bins[bin(v)].push(candidates[i]));
  const peak = Math.max(...bins.map(b=>b.length));
  const peakAt = bins.findIndex(b=>b.length===peak);
  const root = $('#histogram');
  const unit = model==='classifier'?'':' K';
  const digits = model==='classifier'?5:4;
  const bars = el('div','hist-bars');
  bins.forEach((items,j)=>{
    const boundary=i=>(lo+(hi-lo)*i/n).toFixed(digits);
    const name = boundary(j)+'–'+boundary(j+1)+unit+' · '+number(items.length);
    const bar = el('button', 'hist-bin');
    const active = bin(selected)===j && selected>=lo && selected<=hi;
    const fill = el('i');
    fill.style.height = items.length ? Math.max(1,100*items.length/peak)+'%' : 0;
    bar.disabled = !items.length;
    bar.title = name;
    bar.setAttribute('aria-label',name+tr('，查看代表排布',', show an example'));
    if (active) {
      bar.classList.add('selected');
      bar.append(el('span','marker','▼'));
    }
    if(j===peakAt) bar.append(el('span','peak',number(peak)));
    bar.append(fill);
    bar.addEventListener('click',()=> {
      choose(items[0]);
      $('#histogram .selected')?.focus({preventScroll:true});
    });
    bars.append(bar);
  });
  const axis = el('div','hist-axis');
  axis.append(el('span','',lo.toFixed(digits)+unit),el('b','',tr('当前 ','Current ')+selected.toFixed(digits)+unit),
    el('span','',hi.toFixed(digits)+unit));
  root.replaceChildren(bars,axis);
  $('#hist-caption').textContent = tr(
    '纵轴为数量，最高一组有 '+number(peak)+' 个。▼ 指向当前值，点击柱子可载入该组示例。',
    'Bar heights show counts. The largest bin holds '+number(peak)+'. ▼ marks the current value. Select a bar to load an example.'
  );
  showCutoff();
}

function drawEnergy() {
  const [a,b] = pair.masks;
  $('#energy-explain').textContent = tr(
    'A 和 B 的两套回归输入和分类输入逐项相同。在满足这一条件的代表构型中，这对的 MP-1 相对能差最大，达到 '+pair.delta_meV_atom[0].toFixed(3)+' meV/原子。可将它们载入上方晶胞比较。',
    'A and B have identical inputs to both regressors and the classifier. Among representatives with identical inputs, these two have the largest MP-1 gap at '+pair.delta_meV_atom[0].toFixed(3)+' meV/atom. Load either into the cell above.'
  );
  const rows = [current,a,b].map((m,i)=>{
    const r = readings.get(lookup.get(m).rep);
    return [[tr('当前','Selected'),'A','B'][i]+' · '+hex(m), ...r.slice(2,5).map(v=>v.toFixed(3)),r[5].toFixed(4)];
  });
  table('#energy-compare', tr('相对能与最大原子力','Relative energies and maximum force'),
    [tr('排布','ID'), ...modelNames.map(m=>m+tr(' · meV/原子',' · meV/atom')),tr('MP-1 最大力 · eV/Å','MP-1 max force · eV/Å')],rows);
}

function loadAtTop(m) {
  choose(m);
  $('#cell-title').tabIndex=-1;
  $('#cell-title').focus({preventScroll:true});
  $('#cell-title').scrollIntoView({block:'start'});
}

function drawRelaxations() {
  const key = energy.models[Number($('#relax-model').value)];
  const periodic = $('#image-method').value === 'periodic';
  const stats = summary.relaxation[key];
  const result = periodic ? stats.periodic_control : stats;
  const median = result.abs_shift_K.gp21.median.toFixed(5);
  const flips = result.cut_crossings;
  $('#relax-result').textContent = tr(
    '14 个起点的 GP21 预测变化绝对值中位数为 '+median+' K，分类分数跨越 0.750 的有 '+flips+' 个。',
    'Across 14 starts, the median absolute GP21 change is '+median+' K. Classifier crossings at 0.750: '+flips+'.'
  );
  const rows = energy.relaxations[key].map((r, i)=>{
    const start = lookup.get(r.mask).id;
    const end = (periodic ? gp.periodic_profiles : gp.relaxed_profiles)[key][i];
    const button = el('button','',hex(r.mask));
    button.addEventListener('click',()=>loadAtTop(r.mask));
    const change = m => [start,end].map(id=>prediction(id,m,0).toFixed(m === 'classifier' ? 6 : 4)).join(' → ');
    return [button,r.converged?tr('收敛','Converged'):tr('未收敛','Unconverged'),
      r.delta_meV_atom.toFixed(3), r.end_max_force_eV_A.toFixed(6),change('gp4'),change('gp21'),change('classifier')];
  });
  table('#relaxations',tr('固定晶胞弛豫','Fixed-cell relaxation'),
    [tr('排布','ID'),tr('状态','Status'),tr('能量变化 · meV/原子','ΔE · meV/atom'),tr('末态最大力 · eV/Å','Final max force · eV/Å'),
      'GP4 · K','GP21 · K',tr('分类分数','Classifier score')],rows);
}

function exportCIF() {
  const [a,b,c] = cell.lattice_A;
  const lines = [
    'data_Pd4Pb8Bi8_'+hex(current),
    '# Fixed-cell occupancy control based on Verbitsky et al., arXiv:2606.26258v1, Tables S1 and S2.',
    '# Explicit P1 listing of all sites. This ordering is hypothetical and unrelaxed.',
    '_chemical_formula_sum  \'Bi8 Pb8 Pd4\'',
    '_symmetry_space_group_name_H-M  \'P 1\'',
    '_symmetry_Int_Tables_number  1',
    '_cell_length_a  '+a, '_cell_length_b  '+b, '_cell_length_c  '+c,
    '_cell_angle_alpha  90','_cell_angle_beta  90','_cell_angle_gamma  90',
    'loop_', '_symmetry_equiv_pos_as_xyz', "'x,y,z'",
    'loop_', '_atom_site_label', '_atom_site_type_symbol',
    '_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z','_atom_site_occupancy'
  ];
  cell.fractional.forEach((xyz,i)=>{
    const symbol = symbolAt(current,i);
    lines.push([symbol+(i+1), symbol, ...xyz.map(x=>x.toFixed(8)), '1.0'].join(' '));
  });
  saveFile('Pd4Pb8Bi8-'+hex(current)+'.cif',lines.join('\n')+'\n','chemical/x-cif');
}

function exportPopulation() {
  const mode = ['both','hist_only','sym_only'][block()];
  const header = ['id_hex','orbit_rep_hex','multiplicity','space_group','input_mode','gp4_K',
    'gp21_K','classifier','cutoff','passes','MP1_meV_atom','PFT_meV_atom','solo_meV_atom',
    'MP1_max_force_eV_A','PFT_max_force_eV_A','solo_max_force_eV_A'];
  const rows = candidates.map(m=>{
    const {id,rep} = lookup.get(m);
    const e = readings.get(rep);
    const results = predictions.map(model=>prediction(id,model,block()));
    return ['0x'+hex(m),'0x'+hex(rep),e[1],gp.profiles[id][0],mode,...results,cutoff(),
      Number(results[2]>=cutoff()),...e.slice(2)];
  });
  csv('Pd4Pb8Bi8-'+mode+'-'+$('#weight').value+'.csv',[header,...rows]);
}

setupPresets();
setupCell();
$('#undo').addEventListener('click',()=>{if (undo.length) choose(undo.pop(),false);});
$('#shuffle').addEventListener('click',()=>{
  let next;
  do { next = masks[Math.floor(Math.random()*masks.length)]; } while(next===current);
  choose(next);
});
document.addEventListener('keydown',event=>{
  if (event.key==='Escape' && selectedSite!==null) {
    selectedSite=null;
    drawAtoms();
  }
});
$('#jump').addEventListener('submit',event=>{
  event.preventDefault();
  const target = parseMask($('#mask').value.trim());
  if (target===null) {
    $('#mask').setAttribute('aria-invalid','true');
    $('#mask-note').textContent=tr('请输入四位十六进制编号，其中恰有 8 个二进制位为 1，例如 00FF。','Enter four hexadecimal digits with exactly eight set bits, such as 00FF.');
    $('#mask').select();
    return;
  }
  choose(target);
});
for (const id of ['block','metric','weight']) {
  $('#'+id).addEventListener('change',()=>{
    drawValues();
    drawPopulation();
    updateView({id:hex(current)});
  });
}
$('#cutoff').addEventListener('input',()=>{
  showCutoff();
  updateView({id:hex(current)});
});
$('#restore-cut').addEventListener('click',()=>{
  $('#cutoff').value='0.75';
  showCutoff();
  updateView({id:hex(current)});
});
if (location.hash === '#boundary' || initial.get('panel') === 'relax') $('#boundary').open = true;
$('#boundary').addEventListener('toggle',()=>updateView({panel:$('#boundary').open?'relax':'cell'}));
for (const id of ['relax-model','image-method']) $('#'+id).addEventListener('change',()=>{
  drawRelaxations();
  updateView({id:hex(current)});
});
for (const [i,selector] of ['#match-a','#match-b'].entries()) {
  const id = pair.masks[i];
  $(selector).textContent = tr('载入 ', 'Load ') + (i?'B':'A') + ' · '+hex(id);
  $(selector).addEventListener('click',()=>loadAtTop(id));
}
$('#cif').addEventListener('click',exportCIF);
$('#csv').addEventListener('click',exportPopulation);
choose(current,false);
drawRelaxations();
