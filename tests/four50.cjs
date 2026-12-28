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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-50.html')).href);
   await p.waitForSelector('#profile article');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT50)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);

   await has('origin','24 замерам');await shot('split');
   await has('matches','А — другая модель');await has('matches','Г — полная копия');
   await p.locator('#checks input').nth(3).check();
   assert.equal(await p.textContent('#matches'),'Подходят · Г — полная копия');
   await p.locator('#checks input').nth(6).check();await has('matches','Ни одна');
   await p.click('#resetRule');await has('matches','А — другая модель');
   for(const [a,score] of Object.entries({A:8,B:5,C:7,D:8})){
     await p.click('[data-line='+a+']');await has('profile',score+'/8');
     assert.equal(await p.locator('#dilemmas .step').count(),8);
     await overflow();
   }
   await p.click('#blind');await p.click('[data-seat=Z]');
   assert.equal(await p.isVisible('#verdict'),false);
   await p.click('#reveal');await has('verdict','8 на проект');await has('verdict','Ваш выбор Z');await overflow();await shot('meet');
   assert.equal(await p.locator('#verdict details').count(),4);
   await p.click('#restart');assert.equal(await p.isVisible('#verdict'),false);
   await p.click('[data-page=compare]');await overflow();await shot('table');
   await p.evaluate(()=>{
     const seen=new Set();
     for(const btn of document.querySelectorAll('[data-combo]')){
      document.querySelector('[data-combo="'+btn.dataset.combo+'"]').click();
      for(let i=0;i<4;i++){
       document.querySelector('#sites [data-id="'+i+'"]').click();
       seen.add(document.querySelector('#scenario [data-log]').dataset.log);
      }
     }
     if(seen.size!==36)throw Error('combos '+seen.size);
   });
   await p.click('#bench [data-log]');await has('entries','11027');await overflow();
   assert.equal(await p.locator('#who option').count(),37);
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
   }),189);
   await p.selectOption('#who','10723');await has('entries','четыре выхода');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
