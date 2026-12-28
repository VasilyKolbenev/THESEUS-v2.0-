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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-63.html')).href);
   await p.waitForSelector('#game .sea');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT63)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);





   await has('play','8 / 8');await shot('start');
   await p.click('[data-arm=swap]');await has('play','0 / 8');await p.click('[data-trip="3"]');await has('play','Рейс 4 ·');
   await p.click('[data-arm=zero]');await has('play','4 / 8');await overflow();
   await p.click('[data-pair]');await has('past','+68 / -68');await overflow();
   await p.selectOption('#pair','2');await has('past','+32 / -32');await p.locator('#past [data-run]').first().click();
   await has('play','отключён');await p.click('[data-show=results]');await has('scores','92 / 96');await shot('data');await overflow();
   await p.click('[data-model=T]');await has('scores','44 / 48');await p.click('[data-model=S]');await has('scores','48 / 48');
   await p.click('[data-show=raw]');await overflow();
   assert.deepEqual(await p.evaluate(()=>{
     const who=document.getElementById('who'),log=document.getElementById('entries');
     let n=0,r=0;if(who.options.length!==48)throw Error('sessions');
     for(const o of who.options){
       who.value=o.value;who.dispatchEvent(new Event('change'));
       if(!log.textContent.includes('Принятый ответ')||log.textContent.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
       r+=log.querySelectorAll('.warn').length;
     }
     return [n,r];
   }),[156,18]);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
