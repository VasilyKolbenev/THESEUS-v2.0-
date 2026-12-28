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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-57.html')).href);
   await p.waitForSelector('#game .switch');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT57)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);



   await has('phase','01 / 04');await p.click('[data-btn="0"]');await p.click('[data-btn="1"]');await shot('first');
   const click=k=>p.click('[data-page='+k+']');
   await p.click('[data-btn="2"]');await has('phase','02 / 04');await p.click('[data-btn="1"]');
   await has('phase','03 / 04');await p.click('[data-idcard="0"]');await has('phase','04 / 04');await p.click('[data-save="2"]');
   await has('game','Решил жребий');await p.click('#compare');
   await p.click('#duos [data-id=S1]');await has('twin','доверили');await overflow();await shot('decisions');
   await p.click('#view [data-id=A]');await has('twin','жреби');await p.click('#twin [data-log=S1b]');await has('entries','Проба');
   await click('score');await has('findings','10 / 12');await p.click('#models [data-id=T]');await has('findings','4 / 6');await overflow();
   await click('system');await p.selectOption('#walk','T1b');await has('carry','доставлено');await has('carry','Пустая ячейка');await overflow();
   await click('play');await p.click('#restart');await has('game','Связи');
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
   }),160);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
