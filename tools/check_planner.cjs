// Run with Node, playwright-core and a local Chromium executable.
const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright-core');
const pageUrl=pathToFileURL(path.resolve(__dirname,'../website/index.html')).href;
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,
    channel:process.env.CHROME_PATH?undefined:'chrome',args:['--mute-audio','--enable-unsafe-swiftshader']});
  try{
    const errors=[];
    const page=await browser.newPage({viewport:{width:1280,height:960},reducedMotion:'reduce'});
    page.on('pageerror',error=>errors.push(error.message));
    await page.goto(pageUrl);
    await page.waitForSelector('#pick-vu');
    const result=await page.evaluate(()=>{
      const byId=id=>document.getElementById(id);
      const get=sel=>document.querySelector(sel);
      const checks=Array.from(document.querySelectorAll('#parts input'));
      const {rackPitch,pitch,height,width}=window.UNDA_U_CASE;
      let count=0;
      for(let i=0;i<2**checks.length;i++){
        const mask=i^(i>>1);
        checks.forEach((input,j)=>{if(input.checked!==!!(mask&(1<<j)))input.click()});
        const modules=window.UNDA_PRODUCTS.filter((p,j)=>checks[j].checked);
        const bays=modules.reduce((n,p)=>n+p.slots,0);
        for(const mode of ['desk','wide','rack']){
          get('[data-frame='+mode+']').click();
          const test=(truth,reason)=>{if(!truth) throw new Error([mask,mode,reason].join(' '))};
          const step=mode==='rack'?rackPitch:47.65;
          const cols=mode==='desk'?Math.max(1,Math.min(2,bays)):4;
          const rows=Math.ceil(bays/cols);
          const frame=get('#drawing .frame');
          test(!!frame===!!bays,'frame');
          test(document.querySelectorAll('#drawing .speaker').length===(byId('pick-monitor').checked?2:0),'speaker pair');
          test(byId('save').disabled===!modules.length,'save');
          const dimensions=mode==='rack'?'19″ rack  ·  '+rows+'U  ·  482.6 mm across ears':
            cols*pitch+' × '+Number((rows*step).toFixed(2))+' mm with pads';
          test(get('#readout span').textContent===(bays?dimensions:''),'dimensions');
          count++;
          if(!frame)continue;
          test(byId('readout').textContent.includes(bays+' of '+rows*cols+' bays used'),'usage');
          const used=Array(rows).fill(0);
          for(const group of frame.querySelectorAll(':scope > g')){
            if(!group.querySelector('g'))continue;
            const pos=group.transform.baseVal.getItem(0).matrix;
            const row=Math.round(pos.f/step);
            test(row>=0&&row<rows,'panel outside frame');
            test(Math.abs(pos.f-row*step-(mode==='rack'?(step-height)/2:0))<.001,'row not centered');
            test(Math.abs(pos.e-((mode==='rack'?21.3:2)+(pitch-width)/2+used[row]*pitch))<.001,'unaligned bay');
            const panel=group.firstElementChild;
            used[row]+=Math.round(panel.width.baseVal.value/pitch);
          }
          test(used.every(n=>n===cols),'row not filled');
        }
      }
      return count;
    });
    assert.equal(result,768);
    await page.selectOption('#preset','desk');
    await page.uncheck('#pick-player');
    await page.check('#pick-amp');
    assert.match(await page.innerText('#readout'),/6 of 6 bays used/);
    for(const width of [320,390,728,1280,1920]){
      await page.setViewportSize({width,height:950});
      for(const mode of ['desk','wide','rack']){
        await page.click('[data-frame="'+mode+'"]');
        assert.ok(await page.evaluate(()=>{
          const rect=sel=>document.querySelector(sel).getBoundingClientRect();
          const frame=rect('#drawing .frame');
          const first=rect('#drawing .frame > g');
          return first.top>=frame.top && first.bottom<=frame.bottom &&
            frame.top>=rect('.layout').bottom && frame.bottom<=rect('#readout').top &&
            document.documentElement.scrollWidth<=innerWidth;
        }));
      }
    }
    assert.deepEqual(errors,[]);
    console.log(result,'plans and 15 responsive checks passed');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
