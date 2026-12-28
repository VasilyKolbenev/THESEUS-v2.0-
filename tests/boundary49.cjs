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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-49.html')).href);
   await p.waitForSelector('#answers article');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT49)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await has('answers','71335');await shot('winter');
   await p.click('[data-cut=B]');await has('loss','Отключено');await overflow();
   await p.click('#testArms [data-id=safe]');await has('loss','Есть копия');
   assert.equal(await p.locator('#loss .down').count(),0);
   await p.click('#testBoats [data-id=T2]');await p.click('#testArms [data-id=peer]');await has('guess','отключении B');
   await p.click('#wave [data-index="14"]');await has('tick','15');await shot('loss');
   await p.evaluate(()=>{
     const click=(box,k)=>document.querySelector('#'+box+' [data-id="'+k+'"]').click();
     for(const line of ['S0','T0','S1','T1','T2','S2'])for(const arm of ['home','move','safe','peer']){
       click('testBoats',line);click('testArms',arm);
       const list=document.querySelectorAll('#trials tbody tr');
       if(list.length!==8)throw Error('trials');
       for(const row of list){
         const [date,id,prev,post]=Array.from(row.querySelectorAll('td'),x=>x.textContent);
         document.querySelector('#wave [data-index="'+(+date-1)+'"]').click();
         click('cuts',id);
         const numbers=Array.from(document.querySelectorAll('#loss h2'),x=>x.textContent.split(' → '));
         if(numbers.map(x=>x[0]).join(' · ')!==prev||numbers.map(x=>x[1]).join(' · ')!==post)throw Error('readouts');
       }
     }
   });
   await p.click('[data-page=pairing]');await p.click('#compareBoats [data-id=S1]');await has('duet','17285');await has('duet','71335');await overflow();
   await p.click('[data-page=scores]');await overflow();await has('paired','5/6');await shot('scores');
   await p.click('#springs [data-key="49263"]');await has('record','49263');await overflow();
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
    if(keys.size!==54)throw Error('logs '+keys.size);
   });
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
