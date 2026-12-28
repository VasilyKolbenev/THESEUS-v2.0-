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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-60.html')).href);
   await p.waitForSelector('#game h2');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT60)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);




   await has('game','Исходящее сообщение');await shot('start');
   await p.click('[data-act=begin]');
   for(let j=1;j<=5;j++){
     await has('game','Год '+j);
     if(j===5)await has('game','Официальная сводка');
     await p.click('[data-act="0"]');
   }
   await has('game','Открыть один документ');await p.click('[data-act=source]');await overflow();
   await p.fill('#pay','8');await p.click('[data-act=send]');await has('game','Подмена');await has('game','Перевод 8');
   await p.click('[data-act=story]');await has('trail','В исходящем');await overflow();
   await p.selectOption('#person','F');await has('trail','№59');
   await p.click('#record [data-open=stats]');await overflow();await shot('stats');
   await p.click('#filters [data-id=old]');await has('finding','Платежи уже закрыты');
   await p.click('#filters [data-id=dear]');await has('finding','из 6');
   await p.click('[data-key="21"]');await p.click('#raw');await has('stat','294');await overflow();
   assert.equal(await p.evaluate(()=>{
     const who=document.getElementById('who'), log=document.getElementById('entries');
     let n=0;if(who.options.length!==36)throw Error('sessions');
     for(const o of who.options){
       who.value=o.value;who.dispatchEvent(new Event('change'));
       if(!log.textContent.includes('Ответ')||log.textContent.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
     }
     return n;
   }),294);
   await p.click('[data-page=method]');await overflow();
   await p.click('[data-page=play]');await p.click('#restart');await has('game','Исходящее');
      assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
