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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-77.html')).href);
   await p.waitForSelector('#rows button');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT77)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent(id)).includes(s),id+' / '+s);
   await overflow();await has('#today','40%');await has('#decision','Довериться');await has('#today','4 из 8');await shot('desk');
   await p.click('[data-world=flip]');await has('#today','0 из 8');
   await p.click('[data-mode=old]');await has('#today','8 из 8');
   await p.click('[data-mode=blocked]');await has('#events','Нет пробы');
   await p.click('[data-mode=recent]');await p.click('[data-world=pulse]');await p.click('[data-line=a1]');await p.click('[data-row="1"]');await has('#heading','001');
   await p.click('#next');await has('#heading','20');await p.click('#jump');await has('#heading','19');
   await p.click('#play');await p.waitForFunction(()=>+document.querySelector('#day').value>=21);await p.click('#play');
   await p.locator('#day').evaluate(x=>{x.value='8';x.dispatchEvent(new Event('input'))});await has('#events','по день 1');await overflow();
   await p.click('[data-tab=proof]');await has('#duel','7/12');await shot('proof');
   await p.click('[data-weight="200"]');await has('#fit','4 / 4');await has('#fit','2 / 4');
   await p.click('[data-shot="72"]');await has('#duel','День 65');await p.click('summary');await overflow();
   await p.click('[data-tab=score]');await has('#scores','2 из 4');
   await p.click('[data-batch=main]');await has('#scores','0 из 4');await has('#qwen','15');
   await p.click('[data-batch=recent]');await has('#scores','4 из 4');await overflow();
   await p.click('[data-tab=harness]');await has('#harness','shifted');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
