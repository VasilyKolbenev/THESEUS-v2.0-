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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-56.html')).href);
   await p.waitForSelector('#cards strong');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT56)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);



   await has('owner','Кедр');await shot('first');
   const click=k=>p.click('[data-page='+k+']');
   await p.click('#switch');await has('owner','Ива');await p.click('[data-file="1"]');await has('game','сосна');
   await p.click('#bid [data-id="5"]');await has('drop','15');await p.click('#drop');await has('game','15');
   await p.click('#compare');await has('counts','16 / 16');await has('counts','1 / 8');await overflow();await shot('pairs');
   await p.click('#blocks [data-id=SA1]');await p.click('#grid [data-log=SA1W0]');await has('entries','хранения');
   await click('cost');await p.click('#models [data-id=T]');await has('bars','4 / 8');await overflow();
   await p.click('#policies [data-log=TD1I0]');await has('entries','5047');
   await click('next');await overflow();await shot('trace');await has('probeStats','1/5047');
   await p.selectOption('#walk','SD1I0');await has('trace','9979');await p.click('#trace [data-log=T1]');await has('entries','память пуста');
   await click('play');await p.click('#restart');await p.click('#skip');await has('game','пропущена');
   await p.click('#restart');await p.click('[data-file="0"]');await p.click('#keep');await has('game','7574');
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
   }),84);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
