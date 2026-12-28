const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 try{
 for(const [w,h] of [[1370,980],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(5000);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-35.html')).href);
   await p.waitForSelector('#pair .panel');
   const click=async (k,v)=>p.locator('[data-'+k+'="'+v+'"]').click();
   const fit=async()=>{
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+w);
      assert(!/undefined|NaN|\[object Object\]/.test(await p.innerText('body')));
   };
   const capture=async (name)=>{if(process.env.NOUS_QA_OUTPUT)await p.screenshot({path:path.join(process.env.NOUS_QA_OUTPUT,name+w+'.png')})};
   await fit();await capture('main');
   assert((await p.innerText('#pair')).includes('49'));
   assert((await p.innerText('#pair')).includes('50'));
   for(const c of [1,2,3,4]){
     await click('city',c);
     assert.equal(await p.locator('#pair .panel').count(),2);
     await p.locator('#book summary').click();
     for(const t of ['C','V']){
        await click('late',t);
        assert((await p.innerText('#late')).includes(t==='C'?'Вернулся':'Сохранил'));
        await fit();
     }
   }
   await click('tab','saying');await capture('post');
   for(const order of ['AB','BA']){
    await click('order',order);
    for(const mode of ['full','short']){
     await click('mode',mode);
     const cards=await p.locator('#outcome h3').allTextContents();
     assert.deepEqual(cards.map(x=>x[0]),mode==='full'?['B','A']:['A','A']);await fit();
    }
   }
   await click('tab','table');
   let count=0;
   for(const mode of ['a','b','c']){
     await click('series',mode);
     const list=await p.locator('[data-row]').evaluateAll(ns=>ns.map(x=>x.dataset.row));
     assert.equal(list.length,({a:40,b:12,c:8})[mode]);
     for(const item of list){
       await p.locator('[data-row="'+item+'"]').evaluate(z=>z.click());
       assert.equal(await p.locator('#transcript .slab').count(),mode!=='a'||item[1]==='A'?2:'VC'.includes(item[1])?3:4);
       await p.locator('#transcript summary').first().evaluate(z=>z.click());
       await fit();count++;
     }
   }
   await click('tab','years');await fit();
   assert.deepEqual(errors,[]);console.log(w,count,'OK');await p.close();
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
