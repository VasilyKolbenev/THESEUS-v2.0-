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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-53.html')).href);
   await p.waitForSelector('#gates strong');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT53)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);



   await shot('game');
   for(const g of '1311'){
     await p.click('[data-gate="'+g+'"]');
     if((await p.textContent('#round')).includes('02'))await has('trips','В пути');
   }
   await p.fill('#pct','44');await p.click('.go');await has('outcome','66 очков');await has('outcome','67.5%');await overflow();
   await p.click('#restart');assert.equal(await p.textContent('#outcome'),'');
   await p.click('[data-page=watch]');await has('overview','Неизмеренный');await overflow();await shot('watch');
   await p.click('#world [data-id=flat]');await has('overview','сводим');
   await p.click('[data-page=extra]');await has('compare','35.5');await has('story','важнее');await overflow();await shot('extra');
   await has('twins','минимум на 18');await p.click('#third [data-id="3"]');await has('twins','разошлись');
   await p.click('#post [data-id=A]');await has('story','46%');
   await p.click('#worldB [data-id=flat]');await has('story','83%');await overflow();
   await p.click('[data-page=tech]');await has('handoff','3.5');await has('handoff','причал 3');
   await p.click('#memo [data-id=bare]');await has('handoff','7.625');await overflow();
   await p.click('#memo [data-id=relay]');await has('handoff','Записка диспетчера');
   await p.click('[data-page=log]');
   let n=0,steps=0;
   for(const name of ['live','bare','trace','relay','observer','empty','letter','late','tower']){
     await p.click('#filter [data-id='+name+']');
     await p.locator('#list summary').first().click();await overflow();
     n+=await p.locator('#list details').count();
     steps+=await p.locator('#list pre').count();
     assert(!/undefined|NaN/.test(await p.textContent('#list')));
   }
   assert.equal(n,54);assert.equal(steps,182);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
