const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 const play=require('../results/agency36/play.json');
 try{
 for(const [w,h] of [[1370,980],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(5000);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-36.html')).href);
   await p.waitForSelector('#cities');
   const click=async (k,v)=>p.locator('[data-'+k+'="'+v+'"]').first().evaluate(x=>x.click());
   const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
   if(process.env.SHOT36)await p.screenshot({path:'city'+w+'.png',fullPage:true});
   const items=[...play.extra.rows];
   for(const [i,c] of Object.entries(play.cities)){
     items.push(...Object.values(c.branches));
     await click('city',i);
     for(const b of 'FHT'){
       await click('branch',b);
       const page=await p.locator('#view').textContent();
       assert(page.includes(c.branches[b].memo)&&page.includes(c.branches.R.memo));
       if(c.branches.R.note)assert.equal(page.includes(c.branches.R.note),b!=='H');
       await fit();
     }
   }
   await click('tab','memory');
   if(process.env.SHOT36)await p.screenshot({path:'memory'+w+'.png',fullPage:true});
   for(const r of play.extra.rows.filter(v=>v.n!=='4')){
     await click('town',r.n);await click('ord',r.order);await click('variant',r.variant);
     assert((await p.locator('.pair .panel').first().textContent()).includes(r.steps[0].memo));await fit();
   }
   await click('tab','logs');
   for(const [which,count] of Object.entries({first:28,next:12,split:20,all:60})){
     await click('filter',which);assert.equal(await p.locator('.list button').count(),count);
   }
   let count=0;
   for(const row of items){
     await click('show',row.code);
     assert.equal(await p.locator('dialog[open] .turn').count(),row.steps.length);
     for(const [i,step] of row.steps.entries()){
       const v=await p.locator('.turn').nth(i).textContent();
       assert(v.includes(step.screen)&&v.includes(step.op+' '+step.text));
       count++;
     }
     await fit();assert(await p.locator('dialog').evaluate(q=>q.scrollWidth<=q.clientWidth+1));
     await p.keyboard.press('Escape');
   }
   assert.equal(count,92);assert.deepEqual(errors,[]);
   console.log(w,items.length,'sessions',count,'commands OK');await p.close();
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
