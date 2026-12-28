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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-42.html')).href);
   await p.waitForSelector('#tape .trow');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   assert((await p.textContent('#raw')).includes('X / 0 /'));
   await p.click('#next');
   assert((await p.textContent('#memo')).includes('Сравнить одинаковый набор'));
   await p.click('#next');await overflow();
   if(process.env.SHOT42)await p.screenshot({path:'test'+w+'.png',fullPage:true});
   await p.click('#next');await p.click('#next');await overflow();
   assert.equal(await p.locator('#forks article').count(),2);
   await p.click('[data-key=SC]');
   assert((await p.textContent('#after')).includes('Обе копии'));
   await p.click('[data-key=TC]');
   await p.click('[data-page=archive]');await overflow();
   assert.equal(await p.locator('#list details').count(),25);
   await p.click('#list details:nth-child(15) summary');await overflow();
   await p.click('[data-page=code]');await overflow();
   await p.click('[data-page=story]');await p.click('[data-arm="aux.SC"]');await p.click('#next');
   await p.click('#next');await p.click('#prev');await overflow();
   assert.deepEqual(errors,[]);
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
