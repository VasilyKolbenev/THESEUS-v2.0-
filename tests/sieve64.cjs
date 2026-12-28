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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-64.html')).href);
   await p.waitForSelector('#game .grid');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT64)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);






   await shot('start');
   for(const z of ['CK','EK','HK'])await p.click('[data-card='+z+']');
   await has('tip','Обе ячейки');await p.click('#submit');await has('verdict','+62');await overflow();
   await p.click('#submit');await p.click('[data-card=EL]');await p.click('#submit');await has('verdict','+68');await overflow();
   await p.click('#verdict [data-history]');await has('past','Код в памяти');await overflow();
   await p.selectOption('#who','10');await has('past','BL');await p.click('[data-play="10"]');await p.click('#restart');
   await p.click('[data-show=results]');await has('scores','11 из 12');await has('scores','+902');await shot('data');await overflow();
   await p.click('[data-filter=T]');await has('scores','+450');await p.click('[data-filter=S]');await has('scores','+452');
   await p.click('[data-show=raw]');await overflow();
   assert.equal(await p.evaluate(()=>{
     const who=document.getElementById('session'),log=document.getElementById('entries');
     let n=0;if(who.options.length!==84)throw Error('sessions');
     for(const o of who.options){
       who.value=o.value;who.dispatchEvent(new Event('change'));
       if(!log.textContent.includes('Ответ')||log.textContent.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
     }
     return n;
   }),96);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
