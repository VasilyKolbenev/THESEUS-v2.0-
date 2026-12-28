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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-69.html')).href);
   await p.waitForSelector('#plot svg');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT69)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);






   await shot('desk');await has('step','939');await has('main','Перепроверил');await has('edit','Пропустил');
   await p.click('[data-jump="737"]');await has('step','737');await overflow();
   await p.click('[data-jump="929"]');await has('main','Пропустил');await has('edit','Пропустил');await overflow();
   await p.click('[data-jump="977"]');await has('edit','Перепроверил');
   await p.click('#prev');await has('step','976');await p.click('#next');await has('step','977');
   await p.click('#play');await p.waitForFunction(()=>!document.querySelector('#step').textContent.includes('977'));await p.click('#play');
   await p.click('[data-jump="1248"]');await has('diff','92,92');await overflow();
   await p.click('[data-tab=past]');await has('past','13,08');await has('archive','190,24');await overflow();await shot('past');
   await p.click('[data-tab=results]');await has('metrics','16');await has('metrics','91,1');await overflow();
   await p.click('[data-tab=harness]');await has('harness','160');await overflow();
   await p.click('[data-tab=desk]');
   assert.deepEqual(await p.evaluate(()=>{
      const counts=[];
      for(let i=737;i<=1248;i++){
        const s=document.getElementById('seek');s.value=i;s.dispatchEvent(new Event('input'));
        if(document.querySelectorAll('#plot svg').length!==1||document.querySelectorAll('.samples span').length!==16||document.getElementById('desk').textContent.includes('undefined')) counts.push(i)
      }
      return counts
   }),[]);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
