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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-74.html')).href);
   await p.waitForSelector('#signal .track');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT74)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent(id)).includes(s),id+' / '+s);
   await overflow();await has('#transfer','MC2');await shot('desk');
   await p.click('[data-variant=empty]');await has('#transfer','JC3');await has('#transfer','Пустая');
   await p.click('[data-variant=foreign]');await has('#transfer','JC3');
   await p.click('[data-variant=false]');await has('#transfer','MG0');
   await p.click('[data-variant=both]');await has('#transfer','MC2');await overflow();
   await p.click('#desk summary');await has('#prompts','M=1101');await overflow();
   await p.click('[data-reader=local]');await has('#transfer','JG1');
   await p.selectOption('#bio','b1');await has('#title','не открыл');
   await p.click('[data-reader=main]');await p.click('[data-path=terra]');await has('#transfer','MC2');
   await p.selectOption('#bio','d1');await has('#transfer','KG2');await overflow();
   await p.click('[data-option=false]');await has('#transfer','KC4');
   await p.click('[data-tab=manual]');await overflow();
   await p.click('[data-guess=JC]');await has('#proof','Совпадение');await has('#proof','Другая задача');await overflow();
   await p.click('[data-guess=X]');await has('#blindTitle','мало');await p.click('#reset');
   await p.click('[data-tab=results]');await has('#totals','2 / 2');await has('#matrix','Выход');await overflow();
   await p.click('[data-tab=extra]');await has('#minimal','KG2');await p.click('#warning summary');await overflow();
   await p.click('[data-tab=harness]');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
