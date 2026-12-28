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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-76.html')).href);
   await p.waitForSelector('#pulses button');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT76)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent(id)).includes(s),id+' / '+s);
   await overflow();await has('#decision','Проверить');await has('#compare','довериться');await shot('desk');
   await p.click('[data-line=d1]');await has('#decision','Довериться');
   await p.click('[data-stage="0"]');await has('#rates','80');
   await p.click('[data-flip="0"]');await has('#pattern','011');
   await p.click('[data-pattern="0"]');await has('#pattern','000');await overflow();
   await p.click('[data-line=c1]');await p.click('[data-tab=replay]');
   await p.click('#step');await has('#playTitle','Ход 2');
   await p.click('#play');await p.waitForFunction(()=>+document.querySelector('#time').value>4);
   await p.click('#play');await p.click('#end');await has('#running','205');await overflow();
   await p.click('[data-tab=dock]');await has('#letter','30%');await has('#loss','2,5625');
   await p.click('[data-port="4"]');await p.click('[data-fee="1"]');await has('#portAnswer','40%');await overflow();await shot('port');
   await p.click('[data-arm=swap]');await has('#letter','below');
   await p.click('[data-arm=blank]');await has('#letter','пусто');
   await p.click('[data-mode=local]');await has('#succession','Qwen');
   await p.click('[data-tab=lab]');await p.click('[data-mode=switch]');await has('#bridge','2,125');await overflow();
   await p.click('[data-line=a1]');await has('#bridge','осталось пустым');
   await p.click('[data-tab=result]');await has('#totals','1 из 4');await has('#tradeoff','110');await overflow();
   await p.locator('#price').evaluate(x=>{x.value='39';x.dispatchEvent(new Event('input'))});await has('#reprice','равны');
   await p.locator('#price').evaluate(x=>{x.value='40';x.dispatchEvent(new Event('input'))});await has('#reprice','Первое правило дешевле');
   await p.click('#reset');await has('#reprice','Последнее правило дешевле');await overflow();
   await p.click('[data-tab=harness]');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
