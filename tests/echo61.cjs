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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-61.html')).href);
   await p.waitForSelector('#game .line');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT61)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);




   await has('game','Ваша память');await shot('start');
   await p.click('[data-doc=source]');await has('game','Исходящий бланк');await overflow();
   await p.fill('#pay','8');await p.click('#send');await has('game','Ваш перевод 8. Итог 113');await has('game','Другое прошлое');
   await p.click('#game [data-key="19"]');await has('trail','Обе ошибочны');await overflow();
   await p.click('#trail [data-key="13"]');await has('trail','Верны обе');
   await p.click('#record [data-open=stats]');await overflow();await shot('data');
   await p.click('#filters [data-id=T]');await has('compare','12 / 12');
   await p.click('#fees [data-id="0"]');await has('six','открыли 6 из 6');
   await p.click('#fees [data-id="5"]');await has('six','открыли 0 из 6');
   await p.click('#six [data-key="30"]');await p.click('#raw');await has('stat','240');await overflow();
   assert.equal(await p.evaluate(()=>{
     const who=document.getElementById('who'), log=document.getElementById('entries');
     let n=0;if(who.options.length!==60)throw Error('sessions');
     for(const o of who.options){
       who.value=o.value;who.dispatchEvent(new Event('change'));
       if(!log.textContent.includes('Ответ')||log.textContent.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
     }
     return n;
   }),240);
   await p.click('[data-page=method]');await overflow();await has('carry','перенесено 4');
   await p.click('[data-page=play]');await p.click('#restart');await p.click('[data-doc=skip]');await has('game','123');
      assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
