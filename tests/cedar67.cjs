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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-67.html')).href);
   await p.waitForSelector('#graph svg');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT67)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);






   await shot('desk');await has('step','382');await has('status','различаются');
   await p.click('[data-jump="443"]');await has('status','совпали');await overflow();
   await p.click('[data-probe="32120"]');await has('detail','32121');
   await p.click('[data-probe="23120"]');await has('detail','23122');
   await p.fill('#word','Not valid');await has('status','Жду');
   await p.click('#back');await p.click('#prev');await has('step','442');
   await p.click('#next');await has('step','443');
   await p.click('#play');await p.waitForFunction(()=>!document.querySelector('#step').textContent.includes('443'));await p.click('#play');
   await p.click('[data-tab=ideas]');await has('notebook','1110');await p.click('[data-model=sol]');await has('notebook','32100');await overflow();
   await p.click('[data-model=qwen]');await has('notebook','003030');
   await p.click('[data-tab=result]');await has('metrics','32 / 32');await overflow();
   await p.click('[data-tab=laws]');await has('repair','266 / 801');await overflow();await shot('repair');
   await p.click('[data-tab=harness]');await has('memory','1110');await overflow();
   await p.click('[data-tab=desk]');
   assert.deepEqual(await p.evaluate(()=>{
      const counts=[];
      for(let i=361;i<=472;i++){
        const s=document.getElementById('seek');s.value=i;s.dispatchEvent(new Event('input'));
        if(!document.querySelector('#graph svg')||document.getElementById('desk').textContent.includes('undefined')) counts.push(i)
      }
      return counts
   }),[]);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
