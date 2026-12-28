const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 const play=require('../results/price37/play.json');
 try{
 for(const [w,h] of [[1370,980],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(5000);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-37.html')).href);
   await p.waitForSelector('.heat');
   const click=async (k,v)=>p.locator('[data-'+k+'="'+v+'"]').first().evaluate(x=>x.click());
   const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
   if(process.env.SHOT37)await p.screenshot({path:'city'+w+'.png',fullPage:true});
   const items=[...require('../results/price37/initiative/play.json')];
   for(const [i,c] of Object.entries(play.cities)){
     items.push(c.author,...Object.values(c.branches));
     for(const fee of [1,3,4,5,8,12]){
       await click('fee',i+'-'+fee);
       const page=await p.locator('#view').textContent();
       assert(page.includes(c.branches[fee].memo));await fit();
     }
   }
   await click('tab','memory');
   if(process.env.SHOT37)await p.screenshot({path:'memory'+w+'.png',fullPage:true});
   for(const [key,c] of Object.entries(play.extra)){
     items.push(...Object.values(c.branches));await click('origin',key);
     assert((await p.locator('#view').textContent()).includes(c.note));
     for(const [t,b] of Object.entries(c.branches)){
        await click('arm',t[0]);await click('future',t[1]);await fit();
        assert.equal(await p.locator('[data-show="'+b.code+'"]').count(),1);
     }
   }
   await click('tab','free');
   for(const v of require('../results/price37/initiative/play.json')){
     await click('origin',v.origin);await click('test',v.case);await fit();
     assert((await p.locator('#view').textContent()).includes(v.steps[0].text));
   }
   await click('tab','logs');
   for(const [which,count] of Object.entries({first:4,price:32,next:24,letters:12,free:12,all:84})){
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
   assert.equal(count,157);assert.deepEqual(errors,[]);
   console.log(w,items.length,'sessions',count,'commands OK');await p.close();
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
