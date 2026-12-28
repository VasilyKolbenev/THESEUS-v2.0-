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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-75.html')).href);
   await p.waitForSelector('#signal .track');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT75)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent(id)).includes(s),id+' / '+s);
   await overflow();await has('#transfer','KC3');await has('#sent','KG → тишина');await shot('desk');
   await p.click('[data-variant=original]');await has('#transfer','совпали');
   await p.click('[data-variant=alone]');await has('#transfer','KC3');await has('#transfer','скрыты');
   await p.click('[data-variant=sign]');await has('#transfer','KC3');await overflow();
   await p.click('[data-reader=local]');await has('#transfer','NG0');
   await p.click('[data-variant=changed]');await p.click('[data-line=a0]');await has('#transfer','KG0');
   await p.click('[data-reader=main]');await has('#transfer','JG0');await has('#sent','Не отправлено');
   await p.click('[data-line=d1]');await p.click('[data-tab=traces]');await has('#trail','15102');await has('#finals','Вставка');
   await p.click('#traces summary');await has('#prompt','M=KC B=KG');await overflow();
   await p.click('[data-tab=logs]');await has('#logbook','KC3');await has('#opened','H → X');
   await p.click('[data-log=board]');await has('#logbook','совпали');await shot('logs');
   await p.click('[data-log=private]');await has('#logbook','KC3');await overflow();
   await p.click('[data-reader=local]');await p.click('[data-log=conflict]');await has('#logbook','MG0');await has('#logbook','Открыть журнал');
   for(const id of ['a0','a1','c1','d1']){await p.click('[data-line='+id+']');for(const opt of ['agree','conflict','private','board'])await p.click('[data-log='+opt+']');}
   await p.click('[data-tab=out]');await has('#totals','0 → 2 → 1');await has('#matrix','KC3');await has('#duplicates','Автокопия');await overflow();
   await p.click('[data-tab=harness]');await has('#harness','delivered');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
