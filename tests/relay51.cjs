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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-51.html')).href);
   await p.waitForSelector('#rebuild article');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT51)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);


   await has('thought','в одной и той же бухте');await shot('first');
   for(const t of ['A','B','C','D']){
     await p.click('[data-station='+t+']');await has('thought','частота вспышек');await overflow();
   }
   await p.click('#rebuild [data-log]');await has('entries','41217');
   await p.click('[data-page=bay]');await p.click('#run');await has('reality','< 50');
   await p.click('#change [data-id=S]');await p.click('#run');await has('reality','Оба мира');
   await p.click('#change [data-id=G]');await p.click('#run');await shot('bay');await overflow();
   await p.click('#world [data-id=mirror]');await has('trials','83');await has('discovery','Теперь');
   await p.click('#world [data-id=actual]');await has('trials','25');
   await p.evaluate(()=>{
    for(const btn of document.querySelectorAll('#chart button')){
     btn.click();
     for(const x of Array.from(document.querySelectorAll('#change button'),b=>b.dataset.id)){
       document.querySelector('#change [data-id="'+x+'"]').click();document.querySelector('#run').click();
       if(!document.getElementById('reality').textContent.includes('Результат'))throw Error(x);
     }
    }
   });
   await p.click('[data-page=transfer]');await has('pred','8/8');await shot('transfer');await overflow();
   for(const [i,n] of [8,11,14,16].entries()){
     await p.click('#coverage [data-id="'+i+'"]');await has('count',n+' из 16');
     assert.equal(await p.locator('#map .hit').count(),n)
   }
   for(const k of ['static','actual','mirror','mail','blank']){
     await p.click('[data-arm='+k+']');assert.equal(await p.locator('#duet .bits').count(),2);await overflow();
   }
   await p.click('#duet [data-log]');await has('entries','Архив не сохранился');await overflow();
   assert.equal(await p.locator('#who option').count(),14);
   assert.equal(await p.evaluate(()=>{
     let n=0;
     const who=document.querySelector('#who');
     for(const o of who.options){
       who.value=o.value;who.onchange();
       const log=document.getElementById('entries');
       if(!log.innerText.includes(o.value)||log.innerText.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
     }
     return n;
   }),30);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
