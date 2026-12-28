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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-68.html')).href);
   await p.waitForSelector('#signals svg');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT68)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);






   await shot('desk');await has('step','150');await has('past','128');await has('summary','предотвращены');
   await p.click('[data-ch="1"]');await has('summary','с ошибками');await has('decision','Продолжить');await overflow();
   await p.click('#reset');await has('decision','Перепроверить');
   await p.click('[data-jump="211"]');await has('summary','с ошибками');await overflow();
   await p.click('[data-jump="514"]');await has('summary','предотвращены');
   await p.click('[data-ch="3"]');await has('summary','с ошибками');
   await p.click('#prev');await has('step','513');await p.click('#next');await has('step','514');
   await p.click('#play');await p.waitForFunction(()=>!document.querySelector('#step').textContent.includes('514'));await p.click('#play');
   await p.click('[data-tab=attention]');await has('charts','125');await has('charts','128');await overflow();await shot('focus');
   await p.click('[data-id=terra]');await has('charts','87');await overflow();
   await p.click('[data-tab=results]');await has('metrics','35 из 43');await has('cost','184');await overflow();
   await p.click('[data-cost="still"]');await has('cost','24');await overflow();
   await p.click('[data-tab=harness]');await has('memory','69.48');await overflow();
   await p.click('[data-tab=desk]');
   assert.deepEqual(await p.evaluate(()=>{
      const counts=[];
      for(let i=1;i<=736;i++){
        const s=document.getElementById('seek');s.value=i;s.dispatchEvent(new Event('input'));
        if(document.querySelectorAll('#signals svg').length!==4||document.querySelectorAll('.samples span').length!==16||document.getElementById('desk').textContent.includes('undefined')) counts.push(i)
      }
      return counts
   }),[]);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
