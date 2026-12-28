const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 const D=require('../results/method39/play.json');
 try{
 for(const [w,h] of [[1370,980],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(4500);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-39.html')).href);
   await p.waitForSelector('.track');
   const click=async (k,v)=>p.locator('[data-'+k+'="'+v+'"]').first().evaluate(x=>x.click());
   const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
   const check=async text=>assert((await p.locator('#view').textContent()).includes(String(text)),text);
   if(process.env.SHOT39)await p.screenshot({path:'city'+w+'.png',fullPage:true});
   for(const [n,c] of Object.entries(D.cities)){
     await click('city',n);
     for(const test of ['main','far']){
       await click('test',test);
       for(const key of ['end','disabled','delay','mid']){
         await click('view',key);
         const row=key==='disabled'?c.disabled[test]:c.results[test][key];
         await check('→ '+row.net);await check(row.hits+' / 720');await fit();
       }
     }
     for(const q of [1,2,3]){
       await click('round',q);await check(c.record.quarters[q-1].memo);
     }
   }
   await click('tab','twins');
   for(let i=0;i<5;i++){
     await click('buy',1);await click('pick',-1);await check('Верна служба A');await check('Верна служба B');
     await fit();await click('next',1);
   }
   await click('tab','extra');
   for(const t of ['main','far']){
     await click('test',t);await check(D.extra.tests[t].free.net);await fit();
   }
   await click('tab','code');
   await check(D.code.decide);await fit();
   await click('tab','logs');await fit();
   let count=0;
   for(const [k,row] of Object.entries(D.logs)){
     await click('show',k);
     assert((await p.locator('#dt').textContent()).includes(row.model));assert.equal(await p.locator('dialog[open] .turn').count(),row.steps.length);
     for(const [i,step] of row.steps.entries()){
       const v=await p.locator('.turn').nth(i).textContent();
       assert(v.includes(step.screen)&&v.includes(step.op+' '+step.text));
       count++;
     }
     await fit();assert(await p.locator('dialog').evaluate(q=>q.scrollWidth<=q.clientWidth+1));
     await p.keyboard.press('Escape');
   }
   assert.equal(count,37);assert.deepEqual(errors,[]);
   console.log(w,'16 sessions',count,'commands OK');await p.close();
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
