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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-70.html')).href);
   await p.waitForSelector('#title:not(:empty)');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT70)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await overflow();await shot('desk');await has('wins','5 / 16');await has('note','96');
   for(let id of ['k2','n4','h7']){
    await p.click('[data-id='+id+']');await p.click('[data-world="15"]');await has('world','16');await overflow();
   }
   await p.click('[data-tab=life]');await has('step','174');await overflow();await shot('life');
   await p.click('[data-to="512"]');await has('lead','112 против 96');await p.click('#prev');await has('step','511');
   await p.click('#next');await p.click('#play');await p.waitForFunction(()=>document.querySelector('#seek').value>1&&document.querySelector('#seek').value<512);await p.click('#play');
   assert.deepEqual(await p.evaluate(()=>{
      const counts=[];
      for(let i=1;i<=512;i++){
        const s=document.getElementById('seek');s.value=i;s.dispatchEvent(new Event('input'));
        if(document.querySelectorAll('.slots span').length!==8||document.getElementById('life').textContent.includes('undefined')) counts.push(i)
      }
      return counts
   }),[]);
   await p.click('[data-tab=pairs]');await p.click('[data-v=L]');await has('reveal','28 расхождений');await overflow();
   await p.click('[data-set="1"]');await p.click('[data-v=L]');await has('reveal','разные ответы');await overflow();
   await p.click('[data-tab=summary]');await has('table','5 из 16');await overflow();await p.click('[data-tab=harness]');await overflow();await has('harness','128');
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
