const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 const D=require('../results/bench40/play.json');
 try{
 for(const [w,h] of [[1370,980],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(4500);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-40.html')).href);
   await p.waitForSelector('.console');
   const click=async (k,v)=>p.locator('[data-'+k+'="'+v+'"]').first().evaluate(x=>x.click());
   const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
   const check=async text=>assert((await p.locator('#view').textContent()).includes(String(text)),text);
   if(process.env.SHOT40)await p.screenshot({path:'city'+w+'.png',fullPage:true});
   for(const [n,c] of Object.entries(D.cities)){
     await click('city',n);
     for(const t of ['main','far']){
       await click('test',t);
       for(const pair of ['PX','QY','RZ']){
         await click('socket',pair);
         for(const mode of ['before','after','both']){
           await click('mode',mode);
           for(const w of ['on','off']){
             await click('wire',w);
             const val=c.bench[t].measures[mode==='both'?pair:pair[Number(mode==='after')]][Number(w==='off')];
             await check(val.hits+' / 1024');await fit();
           }
         }
       }
     }
     await click('next',1);
   }
   for(const tab of ['city','legacy']){
     await click('tab',tab);
     for(const [n,c] of Object.entries(D.cities)){
       await click('city',n);
       if(tab==='city')for(const a of 'ABC'){
         await click('arm',a);await click('test','main');await check(c.arms[a].main.hits+' из 1024');await fit();
       }
       else {await check(c.arms.D.main.hits+' из 1024');await fit()}
     }
   }
   await click('tab','code');
   await check(D.code.apply);await fit();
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
   assert.equal(count,83);assert.deepEqual(errors,[]);
   console.log(w,'28 sessions',count,'commands OK');await p.close();
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
