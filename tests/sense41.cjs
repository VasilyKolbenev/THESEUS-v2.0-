const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 const D=require('../results/sense41/play.json');
 try{
 for(const [w,h] of [[1370,980],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(4500);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=410)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-41.html')).href);
   await p.waitForSelector('.console');
   const click=async (k,v)=>p.locator('[data-'+k+'="'+v+'"]').first().evaluate(x=>x.click());
   const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
   const check=async text=>assert((await p.locator('#view').textContent()).includes(String(text)),text);
   await click('probe','toggle');await check('Сбой прибора');await fit();
   if(process.env.SHOT41)await p.screenshot({path:'city'+w+'.png',fullPage:true});
   await click('tab','city');
   for(const [n,c] of Object.entries(D.cities)){
     await click('city',n);
     for(const [armMode,z] of Object.entries(c.stats)){
       await click('arm',armMode[0]);await click('mode',armMode[1]);
       await check(z.hits[1]+' / 64');await check(D.logs[z.k].events.at(-1).memo);await fit();
     }
   }
   await click('tab','day');await check(D.pages['TELEGRAM-41.txt']);await fit();
   assert.equal(await p.locator('details').count(),17);
   await click('format','short');await check(D.pages['TELEGRAM-41-short.txt']);
   await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async str=>window.testText=str}}));
   await click('copy','text');
   assert.equal(await p.evaluate(()=>window.testText),D.pages['TELEGRAM-41-short.txt'].trim());
   await click('tab','code');
   await check(D.code.trace);await fit();
   await click('tab','logs');await fit();
   let count=0;
   for(const [k,row] of Object.entries(D.logs)){
     await click('filter',row.arm);
     await click('show',k);
     assert((await p.locator('#dt').textContent()).includes(row.model));assert.equal(await p.locator('dialog[open] .turn').count(),row.events.length);
     for(const [i,step] of row.events.entries()){
       const v=await p.locator('.turn').nth(i).textContent();
       assert(v.includes(step.screen)&&v.includes(step.op+' '+step.text));
       count++;
     }
     await fit();assert(await p.locator('dialog').evaluate(q=>q.scrollWidth<=q.clientWidth+1));
     await p.keyboard.press('Escape');
   }
   assert.equal(count,107);assert.deepEqual(errors,[]);
   console.log(w,'40 sessions',count,'commands OK');await p.close();
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
