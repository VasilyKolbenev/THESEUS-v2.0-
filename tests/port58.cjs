const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 try{
 for(const [w,h] of [[1370,1060],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(4500);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-58.html')).href);
   await p.waitForSelector('#points:not(:empty)');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT58)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);




   await has('points','156');await has('compare','5 из 12');await shot('start');
   await p.click('#fair');await has('cost','76');await has('points','80');
   await p.click('#cap [data-id="28"]');await p.click('#fair');await has('points','112');await has('cost','60');
   await p.click('#agree [data-id=no]');await has('compare','12 из 12');
   await p.fill('#bid','0');await has('cost','172');
   await p.click('#next');await has('fleet','Беру максимум');await overflow();
   await p.click('#year [data-id="2"]');await has('fleet','лимит 5');
   await p.click('#year [data-id="4"]');await has('fleet','по числу мест');await overflow();
   await p.click('#world [data-id=a]');await p.click('#year [data-id="1"]');await has('fleet','конфликтов');
   await p.click('[data-open=score]');await overflow();await has('comment','136');await shot('data');
   await p.click('#memory [data-id=late]');await has('memo','по числу мест');
   await p.click('#memory [data-id=early]');await has('memo','Беру максимум');
   await p.click('[data-open=system]');await overflow();await has('timeline','Год 4');
   await has('split','Три объяснения');await p.click('#sample [data-id=probes]');await has('split','только одно');await overflow();
   await p.click('[data-open=log]');await overflow();await has('stat','93');
   assert.equal(await p.evaluate(()=>{
     const who=document.getElementById('who'), log=document.getElementById('entries');
     let n=0;
     for(const o of who.options){
       who.value=o.value;who.dispatchEvent(new Event('change'));
       if(!log.innerText.includes('Островной порт')||log.innerText.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
     }
     return n;
   }),93);
      assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
