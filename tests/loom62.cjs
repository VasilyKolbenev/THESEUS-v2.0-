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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-62.html')).href);
   await p.waitForSelector('#game .house');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT62)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);





   await shot('game');
   for(const k of 'ABC')await p.click('[data-id='+k+']');
   await has('tip','Лимит');await p.click('[data-id=A]');await p.click('[data-id=C]');
   await p.click('#check');await has('pair','из 4');await overflow();
   await p.click('#pair [data-bio]');await has('trio','Чужая записка');await overflow();
   assert.equal(await p.evaluate(()=>{
      const who=document.getElementById('who');
      for(const o of who.options){
        who.value=o.value;who.dispatchEvent(new Event('change'));
        if(document.querySelectorAll('#trio .triple article').length!==3||document.querySelector('#trio').innerText.includes('undefined'))throw Error(o.value);
      }
      return who.options.length;
   }),18);
   await p.click('#board');await p.click('#restart');await p.click('#check');await has('pair','0 из 4');
   await p.click('[data-show=stats]');await overflow();await has('stats','22 из 22');await shot('results');
   await p.click('#stats [data-raw]');await has('entries','65870604');await overflow();
   assert.equal(await p.evaluate(()=>{
     const who=document.getElementById('raw'),log=document.getElementById('entries');
     let n=0;if(who.options.length!==106)throw Error('sessions');
     for(const o of who.options){
       who.value=o.value;who.dispatchEvent(new Event('change'));
       if(!log.textContent.includes('Ответ')||log.textContent.includes('undefined'))throw Error(o.value);
       n+=log.querySelectorAll('article').length;
     }
     return n;
   }),194);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
