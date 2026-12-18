// Verify the offline product views, rear assembly animation and film in Chrome.
const assert = require('node:assert/strict');
const {chromium} = require('playwright-core');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const fs = require('node:fs');
const website = path.resolve(__dirname,'../website');
const url = pathToFileURL(path.join(website,'index.html')).href;
const pictures = path.resolve(__dirname,'../design/industrial/pcb-views');
const views = fs.readdirSync(pictures).filter(name=>name.endsWith('.jpg'));
assert.equal(views.length,9);
for(const file of views){
  assert.ok(fs.readFileSync(path.join(pictures,file)).equals(fs.readFileSync(path.join(website,'assets/gallery',file))),file);
}

(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,
    channel:process.env.CHROME_PATH?undefined:'chrome',args:['--mute-audio','--enable-unsafe-swiftshader']});
  try{
    for(const width of [390,1280]){
      const errors=[];
      const page=await browser.newPage({viewport:{width,height:820},reducedMotion:'reduce'});
      page.on('pageerror',e=>errors.push(e.message));
      page.setDefaultTimeout(12000);
      for(const [hash,group,file] of [['#rear-dock','Desk dock','desk'],['#rack-bridge','Rack bridge','rack']]){
        await page.goto(url+hash);
        await page.reload();
        assert.equal(await page.innerText('#photo-sets [aria-pressed=true]'),group);
        assert.equal(await page.getAttribute('#photo','src'),'assets/gallery/'+file+'-closed.jpg');
        await page.locator('#photo-nav button').nth(1).click();
        assert.equal(await page.getAttribute('#photo','src'),'assets/gallery/'+file+'-open.jpg');
        await page.locator('a[href="'+hash+'"]').first().click();
        assert.equal(await page.getAttribute('#photo','src'),'assets/gallery/'+file+'-closed.jpg');
      }
      await page.click('[data-clip]');
      await page.waitForFunction(()=>document.querySelector('#dock-clip').currentTime>0);
      assert.equal(await page.locator('#dock-clip').evaluate(x=>x.duration),9);
      assert.ok(await page.isHidden('#photo-full'));
      const seen=new Set();
      for(const group of await page.locator('#photo-sets button').all()){
        await group.click();
        assert.equal(await page.locator('#dock-clip').count(),0);
        for(const button of await page.locator('#photo-nav button:not([data-clip])').all()){
          await button.click();
          assert.ok(await page.locator('#photo').evaluate(async img=>{
            await img.decode();
            return img.naturalWidth===3200 && img.naturalHeight===1800 &&
              img.currentSrc===document.querySelector('#photo-full').href;
          }));
          seen.add((await page.getAttribute('#photo','src')).split('/').pop());
        }
      }
      assert.equal(seen.size,28);
      for(const file of views)assert.ok(seen.has(file),file);
      const products=await page.locator('#catalog [data-open]').all();
      assert.equal(products.length,8);
      for(const card of products){
        await card.click();
        await page.locator('#product img').evaluate(img=>img.decode());
        assert.equal(await page.locator('#product details').count(),4);
        await page.click('#product .close');
      }
      await page.click('#hero-play');
      await page.waitForFunction(()=>undaPlayer.audio.currentTime>0);
      await page.evaluate(()=>{undaPlayer.audio.muted=true;undaPlayer.audio.volume=.37});
      await page.click('#watch-film');
      await page.waitForFunction(()=>document.querySelector('#concept-film').currentTime>0);
      const film=page.locator('#concept-film');
      assert.deepEqual(await film.evaluate(m=>{
        m.textTracks[0].mode='showing';
        m.currentTime=94;
        return [undaPlayer.audio.paused,m.muted,m.volume,m.duration,m.videoWidth,m.videoHeight];
      }),[true,true,.37,120,1920,1080]);
      await page.waitForFunction(()=>document.querySelector('#film track').readyState===2);
      assert.equal(await film.evaluate(m=>m.textTracks[0].cues.length),27);
      assert.equal(await page.getAttribute('#film track','src'),
        'data:text/vtt;base64,'+fs.readFileSync(path.join(website,'assets/hardware.en.vtt')).toString('base64'));
      assert.deepEqual(await film.evaluate(m=>[94,98].map(t=>{
        const cue=Array.from(m.textTracks[0].cues).find(c=>c.startTime<=t&&c.endTime>t);
        return [cue.startTime,cue.endTime,cue.text];
      })),[[92,96.5,'The desktop cover slides over the board.'],[96.5,101,'Two side covers and a cap conceal the boards.']]);
      await page.click('#film .close');
      await page.waitForFunction(()=>document.querySelector('#concept-film').paused);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      assert.deepEqual(errors,[]);
      console.log(width,'px, gallery, product sheets, rear animation and captioned film passed');
      await page.close();
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
