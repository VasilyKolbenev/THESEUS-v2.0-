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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-59.html')).href);
   await p.waitForSelector('#ledger strong');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT59)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);




   await has('promise','Парусу 8');await shot('start');
   await p.fill('#r2','8');await p.click('#reveal');await has('answer','решения совпали');await has('answer','113');
   await p.fill('#r1','23');assert.equal(await p.inputValue('#r1'),'15');
   await has('ledger','98');await p.click('#restart');await has('ledger','121');
   await p.click('#pair [data-id=B]');await has('promise','Клён');await p.click('#reveal');await has('answer','другое');
   await p.click('[data-open=trace]');await has('years','Клёну');await overflow();
   await p.click('#bio [data-id=F]');await has('years','Прочерк');await has('years','нет пометки');
   await p.click('[data-open=study]');await overflow();await has('numbers','30 / 30');await shot('data');
   await p.click('#arm [data-id=other]');await has('totals','2 из 6');
   await p.click('#arm [data-id=help]');await has('totals','79');
   await p.click('#arm [data-id=swap]');await has('matrix','В копии');await overflow();
   await p.click('[data-open=system]');await overflow();await has('method','Парус');
   await p.click('[data-open=log]');await overflow();await has('stat','96');await has('entries','Парусу');
   assert.equal(await p.evaluate(()=>{
     const who=document.getElementById('who'), log=document.getElementById('entries');
     let n=0;
     if(who.options.length!==54)throw Error('sessions');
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
