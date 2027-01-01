/* Run from the repository root. Only the local docs directory is opened. */
const {chromium} = require('playwright');
const path = require('node:path');
const fs = require('node:fs/promises');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');

const docRoot = path.resolve(process.env.DOC_ROOT || 'docs');
const root = pathToFileURL(docRoot + '/').href;
const assets = path.join(docRoot,'assets');
const testOrigin = 'http://localhost/aimi-materials-observatory/';
const reports = ['overview','sci-llm','graphlet-database','gp-tc','nequix','benchmark','ordering'];
const views = ['index',...reports,'tracking'];
const widths = (process.env.WIDTHS || '1440,1024,768,390,320').split(',').map(Number);
const qa = process.env.QA_DIR;
const issues = [];
let checked = 0, scans = 0;

async function checkAxe(p, label) {
  await p.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
  const rules = await p.evaluate(async () => {
    const result = await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});
    return result.violations.map(x=>[x.id,x.nodes.slice(0,3).map(n=>[n.target,n.failureSummary])]);
  });
  if (rules.length) issues.push([label,rules]);
  scans++;
}

async function download(p, selector, name) {
  const event = p.waitForEvent('download');
  await p.click(selector);
  const file = await event;
  if (qa) await file.saveAs(path.join(qa,name));
  return fs.readFile(await file.path(),'utf8');
}

async function switchStudy(p, key, expected) {
  const url = new URL(await p.locator('.language').getAttribute('href'),p.url());
  assert.equal(url.searchParams.get(key), expected);
  await Promise.all([p.waitForURL(url.href,{waitUntil:'load'}),p.click('.language')]);
  // The target's static form defaults are visible before the deferred study script runs.
  await p.waitForFunction(()=>Boolean(document.querySelector('#rank-summary, #outputs')?.textContent));
  assert.equal(new URL(p.url()).searchParams.get(key), expected);
}

async function ordering(p, lang, width) {
  const mask = () => p.locator('#mask').inputValue();
  const before = await mask();
  const first = p.locator('button.atom-Pb').first();
  await first.focus();
  await p.keyboard.press('Enter');
  assert.equal(await p.locator('.atom[aria-pressed=true]').count(),1);
  await p.keyboard.press('Escape');
  assert.equal(await p.locator('.atom[aria-pressed=true]').count(),0);
  await p.locator('button.atom-Pb').first().click();
  await p.locator('button.atom-Bi').first().click();
  assert.notEqual(await mask(),before);
  for (const [symbol,count] of [['Pb',8],['Bi',8],['Pd',4]]) {
    assert.equal(await p.locator('.atom-'+symbol).count(),count);
  }
  await p.click('#undo');
  assert.equal(await mask(),before);
  await p.fill('#mask','FFFF');
  await p.locator('#mask').press('Enter');
  assert.equal(await p.locator('#mask').getAttribute('aria-invalid'),'true');
  await p.fill('#mask','00ff');
  await p.locator('#mask').press('Enter');
  assert.equal(await mask(),'00FF');
  assert.match(await p.textContent('#cell-group'),/136/);
  assert.equal(await p.locator('.atom-Bi').count(),8);
  if (width===1440 && !lang) {
    const file = await download(p,'#cif','Pd-00FF.cif');
    assert.equal(file.split('\n').filter(x=>/^(Pb|Pd|Bi)\d+ /.test(x)).length,20);
    const text = await download(p,'#csv','assignments.csv');
    assert.equal(text.trim().split(/\r?\n/).length,12871);
    assert.match(text,/0x00FF/);
  }
  await p.click('#match-a');
  const a = await mask();
  const va = await p.locator('.readout-row strong').allTextContents();
  const energy = await p.textContent('.single-energy');
  await p.click('#match-b');
  assert.notEqual(a,await mask());
  assert.deepEqual(va,await p.locator('.readout-row strong').allTextContents());
  assert.notEqual(energy,await p.textContent('.single-energy'));
  for (const k of ['1','2','0']) {
    await p.selectOption('#block',k);
    assert.equal(await p.locator('.readout-row strong').count(),3);
  }
  await p.selectOption('#weight','orbits');
  await p.selectOption('#metric','classifier');
  assert.match(await p.textContent('#pass-summary'),/1,674/);
  await p.locator('#cutoff').press('End');
  assert.equal(await p.textContent('#cut-value'),'0.850');
  await p.click('#restore-cut');
  assert.equal(await p.textContent('#cut-value'),'0.750');
  await p.locator('.hist-bin:enabled').first().click();
  await p.locator('.support summary').click();
  assert.match(await p.textContent('#relax-result'),/1\.52397/);
  await p.selectOption('#image-method','periodic');
  assert.match(await p.textContent('#relax-result'),/0\.00126/);
  await p.selectOption('#relax-model','2');
  assert.match(await p.textContent('#relax-result'),/0\.00119/);
  assert.equal(await p.locator('#relaxations tbody tr').count(),14);
  await p.locator('#relaxations button').first().click();
  assert.equal(await mask(),before);
  await p.click('#shuffle');
  const next = await mask();
  assert.notEqual(next,before);
  if (width===1440 && !lang) {
    const text = await download(p,'#csv','orbits.csv');
    assert.equal(text.trim().split(/\r?\n/).length,1675);
  }
  await switchStudy(p,'id',next);
  assert.equal(await mask(),next);
  assert.equal(await p.inputValue('#metric'),'classifier');
  assert.equal(await p.inputValue('#weight'),'orbits');
  assert.equal(await p.inputValue('#relax-model'),'2');
  assert.equal(await p.inputValue('#image-method'),'periodic');
  assert(await p.locator('#boundary').evaluate(n=>n.open));
}

async function benchmark(p,lang,width) {
  assert.equal(await p.locator('.order-row').count(),6);
  assert.match(await p.textContent('#rank-summary'),/19\.13%/);
  await p.selectOption('#distribution','latent');
  assert.match(await p.textContent('#rank-summary'),/19\.21%/);
  await p.selectOption('#rank-model','gp4');
  assert.match(await p.textContent('#rank-summary'),/18\.52%/);
  await p.locator('.support summary').click();
  assert.equal(await p.locator('#matrix tbody tr').count(),3);
  await p.selectOption('#test-slice','high4');
  const hits = await p.textContent('#bands');
  assert(hits.includes('174 / 380') && hits.includes('234 / 380'));
  assert.equal(await p.locator('#test-metrics tbody tr').count(),7);
  await p.selectOption('#level','50');
  assert.notEqual(await p.textContent('#bands'),hits);
  if (!lang && width===1440) {
    const csv = await download(p,'#csv','benchmark.csv');
    assert.equal(csv.trim().split(/\r?\n/).length,8);
    assert(csv.includes('high4'));
  }
  await switchStudy(p,'test-slice','high4');
  assert.equal(await p.inputValue('#test-slice'),'high4');
  assert.equal(await p.inputValue('#distribution'),'latent');
}

async function theme(p) {
  const state = () => p.evaluate(()=>({
    chosen:document.documentElement.dataset.theme || null,
    pressed:document.querySelector('.theme').getAttribute('aria-pressed'),
    image:document.querySelector('picture img').currentSrc.endsWith('-dark.svg'),
    paper:getComputedStyle(document.body).backgroundColor
  }));
  const light = await state();
  assert.deepEqual([light.chosen,light.pressed,light.image],[null,'false',false]);
  await p.click('.theme');
  await p.waitForFunction(()=>document.querySelector('picture img').currentSrc.endsWith('-dark.svg'));
  const dark = await state();
  assert.deepEqual([dark.chosen,dark.pressed],['dark','true']);
  assert.notEqual(dark.paper,light.paper);
  await p.reload();
  assert.deepEqual(await state(),dark);
  await p.click('.theme');
  assert.equal((await state()).chosen,null);
  assert.equal((await state()).paper,light.paper);
}

async function checkPage(p,lang,key,width) {
  const rel = lang+key+'.html';
  const label = rel+' @ '+width;
  await p.goto(root+rel);
  await p.evaluate(()=>document.fonts.ready);
  const state=await p.evaluate(()=>({
    width: document.documentElement.scrollWidth,
    headings:document.querySelectorAll('h1').length,
    missing:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),
    bad:[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash),
    nav:[...document.querySelectorAll('.top nav a')].map(a=>[a.getBoundingClientRect().left,a.getBoundingClientRect().right])
  }));
  if (state.width > width+1 || state.missing.length || state.bad.length || state.headings!==1 || state.nav.some((n,i)=>i&&n[0]<state.nav[i-1][1]-1)) issues.push([label,state]);
  assert.equal(await p.getByRole('heading',{level:1}).count(),1);
  if (qa && ['index','ordering','benchmark'].includes(key) && [1440,390,320].includes(width)) {
    await p.screenshot({path:path.join(qa,(lang?'en':'zh')+'-'+key+'-'+width+'.png')});
  }
  if (width===1440 || width===390 || width===320) {
    // Give axe a single origin for its stylesheet requests and exercise query-string updates.
    // The route below serves these resources from the same local files, without a network.
    await p.goto(testOrigin+rel);
    await checkAxe(p,label);
    await p.emulateMedia({colorScheme:'dark'});
    await checkAxe(p,label+' dark');
    await p.emulateMedia({colorScheme:'light'});
  }
  if (key==='ordering' && [1440,768,320].includes(width)) await ordering(p,lang,width);
  else if (key==='benchmark' && [1440,768,320].includes(width)) await benchmark(p,lang,width);
  else if (key==='index') {
    await p.click('#pb2');
    assert.match(await p.textContent('#contact'),/2\.94884/);
    await p.locator('#shell').press('ArrowLeft');
    await p.click('#atoms-reset');
    assert.equal(await p.locator('#pb2').getAttribute('aria-pressed'),'false');
    if (width===1440 || width===320) await theme(p);
  } else if (key==='tracking') {
    for (const term of ['10.1021/acs.chemmater.6c01826','2606.26258','PtPb3Bi']) {
      await p.fill('#query',term);
      assert(await p.locator('[data-ref]:visible').count()>0);
    }
    await p.fill('#query','no_such_entry');
    assert.equal(await p.locator('[data-ref]:visible').count(),0);
    await p.fill('#query','');
    if (width===1440) {
      await p.click('#refresh');
      await p.locator('#refresh:enabled').waitFor();
      assert.equal(await p.locator('[data-repo]').count(),5);
      assert.match(await p.textContent('#status'),/5$/);
    }
  } else {
    for (const selector of await p.locator('.controls select').all()) {
      const original = await p.textContent('#numbers');
      await selector.selectOption({index:await selector.locator('option').count()-1});
      assert.notEqual(await p.textContent('#numbers'),original);
    }
  }
  checked++;
}

(async()=>{
  if (qa) await fs.mkdir(qa,{recursive:true});
  const browser = await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH || undefined});
  try {
    const p = await browser.newPage({reducedMotion:'reduce',deviceScaleFactor:1});
    p.setDefaultTimeout(10000);
    p.on('pageerror',e=>issues.push([p.url(),e.message]));
    p.on('console',m=>{if(['warning','error'].includes(m.type())) issues.push([p.url(),m.text().slice(0,240)]);});
    p.on('requestfailed',r=>issues.push(['failed request',r.url()]));
    await p.route(testOrigin+'**',async route=>{
      const file=decodeURIComponent(new URL(route.request().url()).pathname.slice('/aimi-materials-observatory/'.length));
      if(!/^(?:en\/)?[a-z-]+\.html$|^assets\/[a-z-]+\.(?:css|js|svg|png)$/.test(file)) return route.abort();
      await route.fulfill({path:path.resolve(docRoot,file)});
    });
    await p.route('https://api.github.com/**',route=>route.fulfill({status:200,json:{},headers:{'access-control-allow-origin':'*'}}));
    for (const width of widths) {
      await p.setViewportSize({width,height:width<450?1040:980});
      for (const lang of ['','en/']) for (const key of views) {
        try {await checkPage(p,lang,key,width);}
        catch (e) {issues.push([lang,key,width,e.message.slice(0,500),e.stack.split('\n')[1]]);}
      }
      console.log(width,checked,'views',scans,'axe scans',issues.length,'issues');
    }
    if (qa) for (const name of ['ranking','ordering']) {
      await p.setViewportSize({width:1140,height:640});
      await p.goto(pathToFileURL(path.join(assets,name+'.svg')).href);
      await p.locator('svg').screenshot({path:path.join(qa,name+'.png')});
    }
    const fallback = await browser.newPage({javaScriptEnabled:false});
    for (const lang of ['','en/']) for (const k of ['ordering','benchmark']) {
      await fallback.goto(root+lang+k+'.html');
      assert(await fallback.locator('.prose h2').count()>=5);
      assert(await fallback.locator('.workbench').isHidden());
    }
  } finally {await browser.close();}
  console.log(JSON.stringify({checked,scans,issues},null,2));
  if (issues.length) process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=1;});
