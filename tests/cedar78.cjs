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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-78.html')).href);
   await p.waitForSelector('#rows button');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT78)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent(id)).includes(s),id+' / '+s);
   await overflow();await has('#score','4 / 4');await has('#probe','101');await shot('desk');
   await p.click('[data-mode=baseline]');await has('#score','144');await has('#score','2 / 4');
   await p.click('[data-world=alt]');await has('#score','4 / 4');await has('#score','72');
   await p.click('[data-mode=agent]');await has('#score','2 / 4');await has('#score','72');await shot('alt');
   await p.click('[data-line="1"]');await has('#verdict','10 ошибок');
   for(let j=0;j<4;j++){await p.click('[data-row="'+j+'"]');await has('#probe',j===1||j===2?'различает':'одинаковые')}
   await p.click('[data-world=main]');await p.click('[data-mode=mirror]');await has('#score','4 / 4');await overflow();
   await p.click('[data-tab=test]');await has('#transfer','24 / 32');await has('#panel','C1 / U');await overflow();await shot('batch');
   await p.click('[data-trial=part]');await has('#panel','D1 / U');
   await p.click('[data-tab=harness]');await has('#notes','triples');await overflow();
   await p.click('[data-tab=path]');await has('#steps','100');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
