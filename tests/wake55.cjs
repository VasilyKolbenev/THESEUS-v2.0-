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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-55.html')).href);
   await p.waitForSelector('#budget strong');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT55)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);



   await has('budget','11 / 13');await shot('first');
   const click=key=>p.click('[data-page='+key+']');
   await p.click('[data-cmd="3"]');await has('readout','волна');assert.equal(await p.locator('[data-cmd="3"]').count(),0);
   await p.click('[data-cmd="4"]');await has('readout','Иней');
   await p.selectOption('#answerA','0');await p.selectOption('#answerD','0');
   await p.click('#submit');await has('actions','2 / 2');await p.click('#compare');
   await has('results','90/100');await has('posts','Иней');await overflow();
   await p.click('#arms [data-id=split]');await has('results','квитанц');await shot('second');
   await p.click('#arms [data-id=mirror]');await has('results','Лён');
   await p.click('#results [data-log="1-mirrorT"]');await has('entries','1-mirrorT');
   await click('radio');await has('count','2 / 4');await has('repnote','независимым');await overflow();await shot('third');
   await p.click('[data-log=VS]');await has('entries','по записи поста A');await overflow();
   await click('harness');await has('ledger','Оставить открытым');await p.click('#sources [data-id=freeS]');await has('ledger','Есть документ');await has('ledger','Оставить открытым');
   await overflow();await click('play');await p.click('#restart');await p.click('[data-cmd="1"]');await p.click('[data-cmd="1"]');await has('budget','13 / 13');
   await click('log');
   assert.equal(await p.evaluate(()=>{
     let n=0;const who=document.getElementById('who');
     for(const o of who.options){
       who.value=o.value;who.onchange();
       const log=document.getElementById('entries');
       if(!log.textContent.includes(o.value)||log.textContent.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
     }
     return n;
   }),186);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
