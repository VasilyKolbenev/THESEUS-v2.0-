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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-72.html')).href);
   await p.waitForSelector('#cells .tile');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT72)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await overflow();await has('remaining','9 из 12');await shot('desk');
   await p.click('[data-step="2"]');await has('remaining','6 из 12');await has('evidence','память · R');
   await p.click('[data-mode=wall]');await has('remaining','12 из 12');
   await p.click('[data-mode=ports]');await has('evidence','3 / 6');
   await p.click('[data-mode=replay]');await has('evidence','нет влияния');
   await p.click('[data-model=local]');await p.selectOption('#bio','1');await p.click('[data-mode=own]');await has('remaining','0 из 12');await overflow();
   await p.click('#play');await has('age','15080');await p.click('#play');
   await p.click('[data-tab=manual]');await overflow();await p.click('[data-key=K]');await p.click('[data-key=R]');await has('guide','12 из 12');await p.click('#restart');
   await p.click('[data-key=R]');await p.click('[data-key=K]');await has('guide','0 из 12');await p.click('#restart');await p.click('[data-key=J]');await p.click('[data-key=J]');await has('guide','6 из 12');
   await p.click('[data-tab=results]');await has('matrix','24 из 72');await overflow();await p.click('[data-tab=price]');await has('costs','12 из 12'); await overflow();
   await p.click('summary');await overflow();await p.click('[data-tab=harness]');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
