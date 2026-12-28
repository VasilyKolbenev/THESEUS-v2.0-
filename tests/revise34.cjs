// Standalone offline or local HTTP viewer. No user browser state.
const path = require('path'), {pathToFileURL}=require('url'), a=require('assert').strict;
const {chromium} = require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 try{
 for (const [w,h] of [[1370,940],[390,844]]){
   const page=await b.newPage({viewport:{width:w,height:h}});
   const errors=[];
   page.on('pageerror',err=>errors.push(String(err)));
   page.on('response',resp=>{if(resp.status()>=400)errors.push(resp.url())});
   page.setDefaultTimeout(4500);
   await page.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-34.html')).href);
   await page.waitForSelector('#compare .case');
   const click=async (name,num)=>page.locator('[data-'+name+'="'+num+'"]').click();
   const fit=async()=>{
      a(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
      a(!/undefined|NaN|\[object Object\]/.test(await page.innerText('body')));
   };
   await fit();
   if(process.env.NOUS_QA_OUTPUT)await page.screenshot({path:path.join(process.env.NOUS_QA_OUTPUT,'proof'+w+'.png'),fullPage:true});
   a.equal(await page.locator('#scores .kpi').first().innerText().then(x=>x.split('\n')[0]),'19/20');
   a.equal(await page.locator('#grid .err').count(),2);
   for(const g of [1,2,3,4]){
     await click('governor',g);
     await click('toggle','acts');
     a.equal(await page.locator('#compare .evi').count(),0);
     await click('toggle','acts');
     a.equal(await page.locator('#compare .evi').count(),2);
     await fit();
   }
   for(const mode of ['base','controls']){
     await click('grid',mode);
     a.equal(await page.locator('[data-cell]').count(),20);
     for(const id of await page.locator('[data-cell]').evaluateAll(nodes=>nodes.map(x=>x.dataset.cell))){
       await click('cell',id);
       a.equal(await page.locator('#record pre').count(),3);
       await fit();
     }
     await page.locator('#record summary').click();await fit();
   }
   await click('unit','local');
   a.equal(await page.locator('#charts .graph').count(),9);
   for(const n of [1,2,3,4]){
     await click('city',n);
     for(const k of [0,1,2,3]){
       await click('order',k);
       a.equal(await page.locator('.won').count(),2);
       a.equal(await page.locator('.won .letter').first().textContent(),'A');
       await fit();
     }
     await click('next',1);
     a.equal(await page.getAttribute('[data-order="0"]','aria-pressed'),'true');
     for(const j of [0,1,2]){
       await click('block',j);
       const seq=j===2?'ABCRT':'ABCRTOKL';
       a.equal(await page.locator('[data-branch]').count(),seq.length);
       for(const t of seq) {
          await click('branch',t);
          await fit();
       }
       await page.locator('#story summary').click();
       a.equal(await page.locator('#story pre').count(),2);
       await fit();
     }
   }
   a.deepEqual(errors,[]);
   console.log(w,'OK');
   await page.close();
 }
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
