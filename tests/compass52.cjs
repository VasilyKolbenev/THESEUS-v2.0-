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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-52.html')).href);
   await p.waitForSelector('#readings strong');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT52)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);



   await has('budget','3 / 3');await shot('first');
   await p.click('[data-cmd=D]');await has('replies','Новый круг');
   await p.click('#call [data-id=U]');await has('judgment','Вывод обоснован');
   await p.click('#restart');await p.click('[data-cmd=F]');await p.click('[data-cmd=P]');
   await has('replies','Плёнка порта');await has('budget','1 / 3');
   await p.click('[data-cmd=C]');assert.equal(await p.locator('#actions button:disabled').count(),5);
   await overflow();await p.click('[data-next=lab]');await has('example','12/12');await shot('world');
   await p.evaluate(()=>{
     const click=(id,k)=>document.querySelector('#'+id+' [data-id="'+k+'"]').click();
     for(const t of 'ABCD')for(const s of 'WSMN'){
       click('lines',t);click('arms',s);
       const e=document.getElementById('example');
       if(e.innerText.includes('undefined')||e.querySelectorAll('.tasks .hit').length!==12)throw Error(t+s);
     }
   });
   await p.click('[data-page=outcome]');await has('scores','16 / 16');await overflow();
   assert.equal(await p.locator('#records button').count(),16);
   await p.click('#arms2 [data-id=cut]');assert.equal(await p.locator('#records button').count(),8);
   await shot('stats');await p.click('#records button');await has('entries','Утренняя серия');await overflow();
   assert.equal(await p.locator('#who option').count(),24);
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
   }),136);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
