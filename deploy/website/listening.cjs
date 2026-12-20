const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const { resolve } = require('node:path');
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH, args:['--mute-audio'] });
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(6000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    const url = name => process.env.ORIGIN ? process.env.ORIGIN + '/' + name : pathToFileURL(resolve('website',name)).href;
    for (const name of ['index.html','download.html','flow.html']) {
      await page.goto(url(name));
      const promise = page.locator('.promise');
      assert.deepEqual(await promise.locator('li').allTextContents(),
        ['100% Local', '100% Open source', '100% Free', '100% Private']);
      assert.match(await promise.innerText(), /without using a network connection/);
      for (const width of [320,375,640,768,931,1280,1920]) {
        await page.setViewportSize({width,height:780});
        const bounds = await promise.boundingBox();
        assert.ok(bounds && bounds.y + bounds.height <= 780, name + ' promise below fold at ' + width);
        const spill = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
        assert.ok(spill <= 1, name+' width '+width+' overflow '+spill);
      }
      console.log(name, 'fits');
    }
    await page.setViewportSize({width:390,height:844});
    const take = page.locator('.takes button');
    assert.equal(await take.count(), 3);
    await take.nth(2).focus();
    await page.keyboard.press('Enter');
    await page.waitForFunction(() => !undaPlayer.audio.paused && undaPlayer.audio.currentTime>=80,null,{timeout:4500});
    await take.nth(0).click();
    await page.waitForFunction(() => undaPlayer.audio.currentTime < 2 && !undaPlayer.audio.paused);
    await take.nth(0).click();
    assert.ok(await page.evaluate(() => undaPlayer.audio.paused));
    await page.getByText('128',{exact:true}).click();
    assert.match(await page.locator('#duration').innerText(), /469 ms/);
    await page.getByText('Offbeat',{exact:true}).click();
    assert.equal(await page.locator('.kick.accent').count(),0);
    await page.getByText('Upper band',{exact:true}).click();
    assert.equal(await page.locator('#levels span').nth(3).innerText(),'25.99%');
    await page.getByText('Full mix',{exact:true}).click();
    assert.equal(await page.locator('#levels span').nth(3).innerText(),'7.05%');
    assert.deepEqual(errors,[]);
    console.log('controls OK');
  } finally { await browser.close(); }
})().catch(error=>{ console.error(error); process.exitCode=1; });
