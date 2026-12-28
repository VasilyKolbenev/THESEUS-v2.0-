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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-48.html')).href);
   await p.waitForSelector('#frames article');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT48)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await has('stamp','437');await has('frames','92407');await shot('sea');
   await p.click('#scenes [data-id=edit]');await has('stamp','273');
   await p.click('[data-key="78195"]');await has('record','B273');
   await p.click('[data-page=sea]');await p.click('#night [data-id="2"]');await has('frames','61087');
   await p.evaluate(()=>{
     const click=(box,k)=>document.querySelector('#'+box+' [data-id="'+k+'"]').click();
     const keys=new Set();
     for(const night of ['1','2'])for(const line of ['S0','T0','S1','T1','T2','S2'])for(const arm of ['own','guest','bare','edit']){
       click('night',night);click('boats',line);click('scenes',arm);
       document.querySelectorAll('#frames .log').forEach(el=>keys.add(el.dataset.key));
       if(document.querySelector('#sea').textContent.includes('undefined'))throw Error('missing');
     }
     if(keys.size!==54)throw Error('sessions '+keys.size);
   });
   await p.click('[data-page=lab]');await overflow();await has('forgery','579');
   await p.click('#names [data-id=yes]');await has('forgery','Янтарь');await has('vote','Обычная');
   await p.click('#digits [data-id=yes]');await has('forgery','859');await shot('lab');
   await p.click('#names [data-id=no]');await has('vote','A859');await overflow();
   await p.click('[data-page=result]');await has('follow','2 из 6');await overflow();await shot('scores');
   await p.click('#counts [data-key="30563"]');await has('record','Помню');await overflow();
   await p.evaluate(()=>{
    let keys=new Set();
    for(const boat of ['S0','T0','S1','T1','S2','T2']){
      document.querySelector('#logboats [data-id="'+boat+'"]').click();
      const ids=Array.from(document.querySelectorAll('#indexes button'),x=>x.dataset.id);
      for(const id of ids){
       document.querySelector('#indexes [data-id="'+id+'"]').click();
       if(!document.querySelector('#record h2').textContent.includes(id))throw Error(id);
       if(document.querySelector('#record').textContent.includes('undefined'))throw Error('missing log');
       keys.add(id);
      }
    }
    if(keys.size!==72)throw Error('logs '+keys.size);
   });
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
