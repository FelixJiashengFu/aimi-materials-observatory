'use strict';
const $=sel=>document.querySelector(sel);
const all=sel=>[...document.querySelectorAll(sel)];
const zh=document.documentElement.lang.startsWith('zh');
const tr=(a,b)=>zh?a:b;
const data=JSON.parse($('#evidence').textContent);
const page=document.body.dataset.page;
document.body.classList.add('ready');
const themeButton=$('.theme'),systemDark=matchMedia('(prefers-color-scheme: dark)');
function applyTheme(){
  const chosen=document.documentElement.dataset.theme,dark=chosen?chosen==='dark':systemDark.matches;
  themeButton.setAttribute('aria-pressed',String(dark));
  all('picture source').forEach(s=>{s.media=chosen?(dark?'all':'not all'):'(prefers-color-scheme: dark)'});
}
themeButton.addEventListener('click',()=>{
  const next=themeButton.getAttribute('aria-pressed')==='true'?'light':'dark',root=document.documentElement;
  // Choosing what the system already shows returns the page to following the system.
  const follow=(next==='dark')===systemDark.matches;
  if(follow)delete root.dataset.theme;else root.dataset.theme=next;
  try{if(follow)localStorage.removeItem('theme');else localStorage.setItem('theme',next)}catch{}
  applyTheme();
});
systemDark.addEventListener('change',applyTheme);
applyTheme();
const other=$('.language');
const alternate=other.getAttribute('href');
function updateHash(){
  other.setAttribute('href',alternate+location.search+location.hash);
}
updateHash();
window.addEventListener('hashchange',updateHash);
if ($('aside')) {
  const sections=all('.prose h2'), links=all('aside nav a');
  function updateToc(){
    const h=sections.filter(x=>x.getBoundingClientRect().top<120).at(-1)||sections[0];
    links.forEach(x=>x.classList.toggle('active',x.hash==='#'+h.id));
  }
  updateToc();
  addEventListener('scroll',updateToc,{passive:true});
  all('.mobiletoc a').forEach(a=>a.addEventListener('click',()=>{$('.mobiletoc').open=false}));
}
function scene(){
 const canvas=$('#shell'),ctx=canvas.getContext('2d');
 if(!ctx)return;
 const atoms=[{element:'Pt',displacement_A:[0,0,0],center:true},...data.neighbors];
 const col={Pt:['#f5fff9','#65dabe','#108375','#154944'],Pb:['#ffffff','#d0e2ef','#7f9cad','#354e62'],Bi:['#fff9de','#ffad7d','#da613e','#893223']};
 let highlighted=false,az=-2.27,pitch=1.16,running=false,id,prev=0,drag;
 function stroke(a,b,c,w=1){
  ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.lineWidth=w;ctx.strokeStyle=c;ctx.stroke()
 }
 function circle(x,y,r,fill){
  ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fillStyle=fill;ctx.fill()
 }
 function draw(){
  const width=canvas.clientWidth;
  if(!width)return;
  let r=window.devicePixelRatio||1;
  const height=canvas.clientHeight;
  if(canvas.width!==Math.round(width*r)||canvas.height!==Math.round(height*r)){
   canvas.width=Math.round(width*r);canvas.height=Math.round(height*r)
  }
  ctx.setTransform(r,0,0,r,0,0);
  ctx.clearRect(0,0,width,height);
  const ox=width*.5,oy=height*.535,size=Math.min(width*.33,height*.414);
  ctx.save();
  ctx.translate(ox,oy);
  for(let x=-12;x<=12;x++)for(let y=-9;y<=9;y++){
    const d=width/24;
    if((Math.abs(x)<10||y>-6)&&Math.abs(y*d)<height*.43)circle(x*d,y*d,.8,'#31505b')
  }
  for(let r of [.64,1]){
    ctx.strokeStyle='#30505b';ctx.lineWidth=1;ctx.beginPath();ctx.arc(0,0,r*size,0,Math.PI*2);ctx.stroke()
  }
  for(let k=0;k<72;k++){
    let u=Math.sin(k*Math.PI/36),v=Math.cos(k*Math.PI/36);
    let len=k%6===0?9:3;
    stroke({x:u*(size+2),y:v*(size+2)},{x:u*(size+len),y:v*(size+len)},'#497078')
  }
  const project=([x,y,z])=>{
    const a=x*Math.cos(az)+y*Math.sin(az),b=-x*Math.sin(az)+y*Math.cos(az);
    const depth=b*Math.cos(pitch)+z*Math.sin(pitch);
    const s=size/3.52*(1+depth*.034);
    return {x:a*s,y:(b*Math.sin(pitch)-z*Math.cos(pitch))*s,z:depth}
  };
  const pos=atoms.map(a=>({...a,...project(a.displacement_A)}));
  const scale=size/163;
  for(let p of pos) p.r=scale*(p.center?27:(p.element==='Pt'?20:19)+p.z*1.30);
  for(let p of pos.slice(1)){
    let back=p.z<0;
    stroke({x:0,y:0},p,back?'#476570':'#71969d',7.4*scale);
    stroke({x:0,y:-scale}, {x:p.x,y:p.y-scale},back?'#729099':'#afd6ce',2.3*scale)
  }
  for(let p of [...pos].sort((a,b)=>a.z-b.z)){
    const selected=highlighted&&p.element==='Pb'&&p.d_A<2.96;
    if(selected){ctx.strokeStyle='#fbd390';ctx.lineWidth=2.5;ctx.beginPath();ctx.arc(p.x,p.y,p.r+4,0,Math.PI*2);ctx.stroke()}
    let [hi,mid,shade,edge]=col[p.element];
    const g=ctx.createRadialGradient(p.x-p.r*.34,p.y-p.r*.38,0,p.x,p.y,p.r);
    g.addColorStop(0,hi);g.addColorStop(.44,mid);g.addColorStop(.9,shade);g.addColorStop(1,edge);
    circle(p.x,p.y,p.r,g);
    if(p.center){
      ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#092e31';ctx.font='700 '+Math.max(12,15*scale)+'px system-ui';
      ctx.fillText('Pt',0,0)
    }
  }
  const marked=[pos[1],pos.filter(x=>x.element==='Pb'&&x.d_A<2.96).sort((a,b)=>b.x-a.x)[0]];
  for(const p of marked){
    if(Math.abs(p.x)<size*.26||Math.abs(p.y)>size*.87)continue;
    const dir=p.x>0?1:-1;
    const x=dir*(width*.47-1),y=p.y+(p.y>0?18:-18)*scale;
    const label=p.d_A.toFixed(3)+' Å';
    ctx.textBaseline='middle';ctx.textAlign=dir>0?'right':'left';
    ctx.font=(width<400?10:12)+'px ui-monospace,monospace';
    const stop=x-dir*(ctx.measureText(label).width+6);
    if(Math.abs(stop-p.x)>p.r+5&&dir*(stop-p.x)>0){
      stroke({x:p.x+dir*p.r,y:p.y},{x:stop,y},'#709298');
      ctx.fillStyle='#ccdedf';ctx.fillText(label,x,y)
    }
  }
  ctx.restore()
 }
 function frame(t){if(!running)return;if(prev)az+=Math.min(50,t-prev)*.00032;prev=t;draw();id=requestAnimationFrame(frame)}
 function play(val){
  running=val;
  $('#rotate').textContent=val?tr('暂停','Pause'):tr('旋转','Rotate');
  $('#rotate').setAttribute('aria-pressed',String(val));
  cancelAnimationFrame(id);
  if(val){prev=0;id=requestAnimationFrame(frame)}
 }
 function reset(){play(false);az=-2.27;pitch=1.16;highlighted=false;highlight()}
 function highlight(){
  $('#pb2').setAttribute('aria-pressed',String(highlighted));
  $('#contact').textContent=highlighted?tr('两处 Pt–Pb2 · 2.94884 Å','Two Pt–Pb2 · 2.94884 Å'):tr('拖动旋转 · 3.10 Å 内的近邻','Drag to rotate · 3.10 Å shell');
  draw()
 }
 $('#pb2').onclick=()=>{highlighted=!highlighted;highlight()};
 $('#atoms-reset').onclick=reset;
 $('#rotate').onclick=()=>play(!running);
 canvas.addEventListener('keydown',ev=>{
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home'].includes(ev.key))return;
  ev.preventDefault();play(false);
  if(ev.key==='Home'){reset();return}
  az+=ev.key==='ArrowLeft'?-.16:ev.key==='ArrowRight'?.16:0;
  pitch+=ev.key==='ArrowUp'?-.16:ev.key==='ArrowDown'?.16:0;
  draw()
 });
 canvas.addEventListener('pointerdown',ev=>{
  play(false);drag={x:ev.clientX,y:ev.clientY};canvas.setPointerCapture(ev.pointerId)
 });
 canvas.addEventListener('pointermove',ev=>{
  if(!drag)return;
  az+=(ev.clientX-drag.x)*.010;
  pitch+=(ev.clientY-drag.y)*.010;
  drag={x:ev.clientX,y:ev.clientY};draw()
 });
 for(let key of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(key,()=>drag=null);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)play(false)});
 new ResizeObserver(draw).observe(canvas);
 reset()
}
function display(items,explain,meter){
 const box=$('#numbers');
 box.replaceChildren();
 const results=document.createElement('div');results.className='results';
 for(const [label,value]of items){
  const cell=document.createElement('div'),b=document.createElement('b'),s=document.createElement('span');
  s.textContent=label;b.textContent=value;cell.append(s,b);results.append(cell)
 }
 box.append(results);
 if(meter){
  const bar=document.createElement('div'),fill=document.createElement('i'),ref=document.createElement('b');
  bar.className='meter';bar.setAttribute('aria-hidden','true');
  fill.style.width=meter[0]+'%';ref.style.left=meter[1]+'%';
  bar.append(fill,ref);box.append(bar)
 }
 const text=document.createElement('p');text.className='explain';text.textContent=explain;box.append(text)
}
const pct=(n,d=1)=>(100*n).toFixed(d)+'%';
function evaluate(){
 if(page==='sci-llm'){
  const c=data.cases.find(v=>v.id===$('#case').value);
  const target=(c.truth==='No'?'Tcn':'Tc')+' = '+c.target_K+' K';
  const msg=tr(['数字与类别命中，仍没有证据定位。','10.009 K 落在容差内。','10.011 K 超过容差，只有类别得分。','2 K 是最低未观察到转变的温度。','弃答与错误类别在日志中分开。','回答的类别与证据相反。','99 K 这个多余的值没有被本项惩罚。','类别正确，缺少温度。'],
               ['The answer matches but has no citation.','10.009 K is inside tolerance.','10.011 K fails the tolerance test.','2 K is a measurement floor.','Abstention is recorded separately.','The class reverses the claim.','The spurious 99 K carries no penalty here.','The class is correct but the temperature is missing.']);
  display([[tr('参考记录','Reference'),target],[tr('计分','Score'),c.score+' / 2'],[tr('引用数','Sources'),'0']],msg[data.cases.indexOf(c)])
 }else if(page==='graphlet-database'){
  const i=Number($('#channel').value),j=data.indices[i],k=data.names.indexOf(data.fields[i]);
  const v=data.resolution[$('#bins').value][$('#crystal').value];
  display([[tr('同名通道下标','Index by name'),j+' → '+k],[tr('键长 W₁','Pair W₁'),v.bond_length_W1_A.toFixed(5)+' Å'],[tr('变化通道','Changed'),v.changed+' / 79']],
    $('#bins').value+tr(' 箱 · 按名称得到 ',' bins · By name, ')+data.fields[i]+tr('。若直接复用旧下标，会取到 ',' is selected. Reusing the old index gives ')+data.names[j]+tr('。','.') )
 }else if(page==='gp-tc'){
  const n=$('#nominal').value,r=data.report[$('#slice').value],hits=r.coverage_counts[n],value=hits/r.n;
  const c=data.thresholds.find(x=>x.cut===Number($('#cut').value));
  display([[tr('区间内','Covered'),hits+' / '+r.n],[tr('实际覆盖率','Coverage'),pct(value)],[tr('回归平均绝对误差','Regression MAE'),r.mae_K.toFixed(2)+' K']],
     tr('绿条为观测覆盖率，竖线为名义值。分类测试中，','Bar shows observed coverage, marker shows nominal. Classification yields ')+c.tp+tr(' 个真阳性，',' true positives, ')+c.fp+tr(' 个假阳性，召回率 ',' false positives and recall ')+pct(c.recall)+tr('。','.'),[value*100,Number(n)])
  const cal=data.calibration[$('#cal').value],line=document.createElement('p');
  line.className='calnote';
  line.textContent=tr('100 次分组拆分，目标 95%。覆盖率中位数 ','100 grouped splits targeting 95%. Median coverage ')+pct(cal.coverage[1],2)+tr('，平均全宽中位数 ','. Median mean width ')+cal.mean_full_width_K[1].toFixed(2)+' K.';
  $('#numbers').append(line)
 }else if(page==='nequix'){
  const k=$('#model').value,m=data.models[k],r=m.steps.find(x=>x.h_A===Number($('#step').value));
  display([[tr('自动微分','Autodiff'),m.ad_eV_A2.toFixed(5)],[tr('中心差分','Finite diff.'),r.fd.toFixed(5)],[tr('绝对差','Absolute gap'),r.abs_delta.toFixed(6)]],
   tr('曲率单位为 eV/Å²。','Curvatures in eV/Å². ')+'F(−h) = '+r.Fminus.toFixed(6)+', F(+h) = '+r.Fplus.toFixed(6)+' eV/Å. '+tr('同一权重下，PtPb₃Bi 最大原子力为 ','For the same weights the maximum atomic force in PtPb₃Bi is ')+data.pt[k].max_force_eV_A.toFixed(5)+' eV/Å.')
 }
}
function tracker(){
 const search=$('#query'),list=all('[data-ref]');
 const clean=s=>s.normalize('NFKC').toLowerCase().replace(/[\s‐‑-]+/g,'');
 search.oninput=()=>{
  const word=clean(search.value);let n=0;
  for(const li of list){li.hidden=!clean(li.textContent+' '+decodeURIComponent(li.querySelector('a').href)).includes(word);if(!li.hidden)n++}
  $('#refcount').textContent=n+' / '+list.length+(n===0?tr('，换个关键词试试',' — try another term'):'')
 };
 const btn=$('#refresh'),state=$('#status');
 async function get(url){
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),16000);
   try{
    const r=await fetch('https://api.github.com/repos/'+url,{credentials:'omit',signal:controller.signal,cache:'no-store'});
    if(!r.ok)throw Error(String(r.status));return await r.json()
   }finally{clearTimeout(timer)}
 }
 btn.onclick=async()=>{
  btn.disabled=true;
  state.textContent=tr('正在查询公开提交…','Reading public commits…');
  let changes=0,unknown=0;
  await Promise.all(all('[data-repo]').map(async cell=>{
    const repo=cell.dataset.repo,pin=Object.values(data).find(p=>p.repo===repo);
    cell.textContent='…';
    try{
      const r=await get(repo),branch=r.default_branch;
      const c=await get(repo+'/commits/'+encodeURIComponent(branch));
      if(!/^[0-9a-f]{40}$/.test(c.sha))throw Error();
      const same=pin.sha===c.sha&&pin.branch===branch;
      if(!same)changes++;
      cell.textContent=same?tr('一致 ','Same '):tr('待复核 ','Review ');
      const a=document.createElement('a');
      a.href='https://github.com/'+repo+(same?'/commit/'+c.sha:'/compare/'+pin.sha+'...'+c.sha);
      a.textContent=(branch!==pin.branch?branch+' ':'')+c.sha.slice(0,8);
      cell.append(a)
    }catch{
      cell.textContent=tr('未能读取，可重试','Unavailable, retry');unknown++
    }
  }));
  state.textContent=new Date().toLocaleString(zh?'zh-CN':'en-CA')+tr('　待复核 ','　Needs review ')+changes+tr('　未能读取 ','　Unavailable ')+unknown;
  btn.disabled=false
 }
}
if(page==='index')scene();
if(page==='tracking')tracker();
if($('.controls')){
 all('.controls select').forEach(s=>s.addEventListener('change',evaluate));
 evaluate()
}
