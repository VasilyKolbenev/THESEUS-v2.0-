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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-65.html')).href);
   await p.waitForSelector('#graphic svg');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT65)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);






   await shot('life');
   await has('detail','Кедр поправил');
   await p.selectOption('#branch','cut');await overflow();
   await p.click('#prev');await has('step','146');
   await p.click('#next');await has('step','147');
   await p.click('[data-goto="1"]');await has('step','001');
   await p.click('#play');await p.waitForFunction(()=>!document.querySelector('#step').textContent.includes('001'));await p.click('#play');
   await p.click('[data-goto="97"]');await has('step','097');await overflow();
   await p.click('[data-record]');await has('log','credits');await p.click('[data-back]');
   await p.click('[data-tab=control]');await has('comparison','48 из 48');await overflow();
   await p.click('[data-group=echo]');await has('comparison','0 из 24');await overflow();
   await p.click('[data-tab=model]');await has('inference','158/176');
   await p.selectOption('#pair','122');await has('answers','Ответ A');await overflow();
   await p.click('[data-tab=journal]');await p.selectOption('#which','168');await has('log','Такт 168');await overflow();
   assert.deepEqual(await p.evaluate(()=>{
      const counts=[];
      for(let i=1;i<=168;i++){
        const s=document.getElementById('seek');s.value=i;s.dispatchEvent(new Event('input'));
        if(!document.querySelector('#graphic svg')||document.getElementById('detail').textContent.includes('undefined')) counts.push(i)
      }
      return counts
   }),[]);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
