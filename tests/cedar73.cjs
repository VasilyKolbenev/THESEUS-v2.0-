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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-73.html')).href);
   await p.waitForSelector('#station .lamp');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT73)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent(id)).includes(s),id+' / '+s);
   await overflow();await has('#chapter','Один заряд');await shot('desk');
   await p.click('[data-step="2"]');await has('#evidence','Верно · 1');
   await p.click('[data-mode=copy]');await has('#evidence','0110');await has('#evidence','1000');
   await p.click('summary');await has('#prompts','External dawn copies: L=0110');
   await p.click('[data-mode=other]');await overflow();await p.selectOption('#bio','s3');await has('#label','Контроль');
   await p.click('[data-model=local]');await p.selectOption('#bio','l3');await p.click('[data-mode=only]');await has('#evidence','Без данных');await overflow();
   await p.click('#play');await has('#age','15 093');await p.click('#play');
   await p.click('[data-tab=manual]');await overflow();await p.click('[data-action=sky]');await has('#verdict','неизвестно');
   await p.click('[data-answer=X]');await has('#result','0, 1, 2, 3, 4');
   await p.click('[data-action=save]');await p.click('[data-answer="1"]');await has('#result','Верно');await overflow();
   for(const k of ['copy','other']){await p.click('[data-try='+k+']');await p.click('[data-action=sky]');await has('#verdict','возможно')}
   await p.click('#reset');await has('#verdict','Выбери');
   await p.click('[data-tab=results]');await has('#resultsTable','9 / 9');await has('#matrix','Оператор');await overflow();
   await p.click('[data-tab=extra]');await has('#contrast','3 / 3');await overflow();
   await p.click('[data-tab=harness]');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
