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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-66.html')).href);
   await p.waitForSelector('#twins svg');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT66)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);






   await shot('fork');
   await has('step','236');await has('verdict','2 из 2');
   await p.check('#cut');await has('verdict','1 из 2');await overflow();
   await p.click('[data-goto="249"]');await has('verdict','1 из 2');await overflow();
   await p.click('[data-goto="170"]');await has('action','повтор');
   await p.click('#prev');await has('step','169');await has('action','Пропуск');await overflow();
   await p.click('#next');await has('step','170');
   await p.click('#play');await p.waitForFunction(()=>!document.querySelector('#step').textContent.includes('170'));await p.click('#play');
   await p.click('[data-goto="334"]');await has('action','C · сдвиг');await overflow();
   await p.click('[data-record]');await has('record','commitment');await p.click('#record [data-goto]');
   await p.click('[data-tab=study]');await has('analysis','24 из 32');await has('analysis','14 из 32');await overflow();await shot('study');
   await p.click('[data-group="3"]');await has('analysis','12 из 16');await overflow();
   await p.click('[data-tab=transfer]');await has('grouped','910');await overflow();
   await p.click('[data-tab=log]');await p.selectOption('#which','360');await has('record','Такт 360');await overflow();
   await p.click('[data-tab=fork]');
   assert.deepEqual(await p.evaluate(()=>{
      const counts=[];
      for(let i=169;i<=360;i++){
        const s=document.getElementById('seek');s.value=i;s.dispatchEvent(new Event('input'));
        if(document.querySelectorAll('#twins .unit').length!==2||document.getElementById('fork').textContent.includes('undefined')) counts.push(i)
      }
      return counts
   }),[]);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
