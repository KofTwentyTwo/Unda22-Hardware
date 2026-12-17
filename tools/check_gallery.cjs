// Verify the offline product views, rear assembly animation and film in Chrome.
const assert = require('node:assert/strict');
const {chromium} = require('playwright-core');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const url = pathToFileURL(path.resolve(__dirname,'../website/index.html')).href;

(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,
    channel:process.env.CHROME_PATH?undefined:'chrome',args:['--mute-audio','--enable-unsafe-swiftshader']});
  try{
    for(const width of [390,1280]){
      const errors=[];
      const page=await browser.newPage({viewport:{width,height:820},reducedMotion:'reduce'});
      page.on('pageerror',e=>errors.push(e.message));
      page.setDefaultTimeout(12000);
      await page.goto(url+'#rear-dock');
      assert.equal(await page.innerText('#photo-sets [aria-pressed=true]'),'Rear dock');
      await page.click('[data-clip]');
      await page.waitForFunction(()=>document.querySelector('#dock-clip').currentTime>0);
      assert.equal(await page.locator('#dock-clip').evaluate(x=>x.duration),9);
      assert.ok(await page.isHidden('#photo-full'));
      let views=0;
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
          views++;
        }
      }
      assert.equal(views,23);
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
      await page.click('#film .close');
      await page.waitForFunction(()=>document.querySelector('#concept-film').paused);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      assert.deepEqual(errors,[]);
      console.log(width,'px, gallery, product sheets, rear animation and captioned film passed');
      await page.close();
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
