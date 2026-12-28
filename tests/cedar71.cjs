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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-71.html')).href);
   await p.waitForSelector('#lamps article');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT71)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await overflow();await has('step','17');await shot('desk');
   await p.click('[data-model=local]');assert.equal(await p.locator('.fired').count(),6);
   await p.click('[data-to="61"]');await has('phase','Без связи');await p.click('#prev');await has('step','60');await p.click('#next');
   await p.click('[data-to="1"]');await p.click('#play');await p.waitForFunction(()=>+document.querySelector('#seek').value>1);await p.click('#play');
   await p.selectOption('#trio','1');await p.click('[data-model=familiar]');assert.equal(await p.locator('.fired').count(),16);
   assert.deepEqual(await p.evaluate(()=>{
     const bad=[];
     for(let i=1;i<=66;i++){
       let s=document.querySelector('#seek');s.value=i;s.dispatchEvent(new Event('input'));
       if(document.querySelectorAll('.stripe i.focus').length!==3||document.querySelectorAll('#lamps i').length!==48||document.querySelector('#desk').textContent.includes('undefined'))bad.push(i)
     }return bad
   }),[]);
   await p.click('[data-tab=manual]');await overflow();
   for(let j=0;j<4;j++)await p.click('[data-arm="'+j+'1"]');
   assert(await p.locator('[data-arm="41"]').isDisabled());await has('stock','0 из 4');
   await p.click('#reveal');await has('personal','100011');await overflow();await shot('manual');
   await p.click('#undo');await has('stock','4 из 4');
   await p.click('[data-tab=outcomes]');await has('overview','9 / 9');await p.click('[data-view=local]');await has('records','100011');await overflow();
   await p.click('[data-tab=harness]');await has('controls','72'); await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
