/* Refresh the raster images after a visual change. Run from the repository root:
   docs/assets/social.png is the share card, .github/preview holds the README screenshots. */
const {chromium} = require('playwright');
const path = require('node:path');
const fs = require('node:fs/promises');
const {pathToFileURL} = require('node:url');

const local = file => pathToFileURL(path.resolve(file)).href;
const panels = {ordering:'.pd-panel', benchmark:'.rank-panel'};

(async()=>{
  const browser = await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH || undefined});
  try {
    const card = await browser.newPage({viewport:{width:1280,height:640}});
    await card.goto(local('docs/assets/social.svg'));
    await card.screenshot({path:'docs/assets/social.png'});
    await fs.mkdir('.github/preview',{recursive:true});
    for (const colorScheme of ['light','dark']) for (const lang of ['zh','en']) for (const [key,panel] of Object.entries(panels)) {
      const p = await browser.newPage({viewport:{width:1180,height:900},colorScheme,reducedMotion:'reduce'});
      await p.goto(local(`docs/${lang === 'en' ? 'en/' : ''}${key}.html`));
      await p.evaluate(()=>document.fonts.ready);
      const box = await p.locator(panel).boundingBox();
      // WebP is a DevTools format. Playwright itself writes only PNG and JPEG.
      const session = await p.context().newCDPSession(p);
      const shot = await session.send('Page.captureScreenshot',{format:'webp',quality:88,
        clip:{x:box.x,y:box.y,width:box.width,height:560,scale:1.2},captureBeyondViewport:true});
      await fs.writeFile(`.github/preview/${key}-${lang}-${colorScheme}.webp`,Buffer.from(shot.data,'base64'));
      await p.close();
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
