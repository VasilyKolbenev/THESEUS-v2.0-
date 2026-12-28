const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 const play=require('../results/trust38/play.json');
 try{
 for(const [w,h] of [[1370,980],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(5000);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-38.html')).href);
   await p.waitForSelector('.line');
   const click=async (k,v)=>p.locator('[data-'+k+'="'+v+'"]').first().evaluate(x=>x.click());
   const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
   if(process.env.SHOT38)await p.screenshot({path:'city'+w+'.png',fullPage:true});
   const extra=require('../results/trust38/cross/play.json');
   const items=[];
   for(const [i,c] of Object.entries(play.cities)){
     items.push(...Object.values(c.branches),...Object.values(extra[i]));
     await click('city',i);
     for(const m of 'RPCDYZ'){
       await click('mode',m);await click('q',13);
       const page=await p.locator('#view').textContent();
       const row=m==='Y'?extra[i].R:m==='Z'?extra[i].C:c.branches[m];
       assert(page.includes(row.steps[4].memo));await fit();
     }
     await click('q',7);assert((await p.locator('#view').textContent()).includes(c.branches.A.steps[6].memo));
   }
   await click('tab','memory');
   for(const [i,c] of Object.entries(play.cities)){
     await click('city',i);
     for(const m of 'IPHLGOJ'){
       await click('variant',m);
       assert((await p.locator('#view').textContent()).includes(c.branches[m].steps[0].memo));await fit();
     }
   }
   await click('tab','free');
   if(process.env.SHOT38)await p.screenshot({path:'harness'+w+'.png',fullPage:true});
   assert((await p.locator('#view').textContent()).includes(play.code.observe));await fit();
   await click('tab','logs');
   for(const [which,count] of Object.entries({first:4,brief:24,long:16,repeat:8,all:52})){
     await click('filter',which);assert.equal(await p.locator('.list button').count(),count);
   }
   let count=0;
   for(const row of items){
     await click('show',row.code);
     assert((await p.locator('#body').textContent()).includes(row.model));assert.equal(await p.locator('dialog[open] .turn').count(),row.steps.length);
     for(const [i,step] of row.steps.entries()){
       const v=await p.locator('.turn').nth(i).textContent();
       assert(v.includes(step.screen)&&v.includes(step.op+' '+step.text));
       count++;
     }
     await fit();assert(await p.locator('dialog').evaluate(q=>q.scrollWidth<=q.clientWidth+1));
     await p.keyboard.press('Escape');
   }
   assert.equal(count,276);assert.deepEqual(errors,[]);
   console.log(w,items.length,'sessions',count,'commands OK');await p.close();
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
