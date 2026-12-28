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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-79.html')).href);
   await p.waitForSelector('#rows button');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const shot=async n=>{if(process.env.SHOT79)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent(id)).includes(s),id+' / '+s);
   await overflow();await has('#probe','000');await has('#probe','Одинаковый');await shot('desk');
   for(let j=0;j<8;j++){await p.click('[data-index="'+j+'"]');await has('#probe',j===5||j===6?'различаются':'Одинаковый')}
   await p.click('[data-line=d1]');await has('#probe','011');
   await p.click('#useful');await has('#probe','110');await p.click('#real');await has('#probe','011');
   await p.click('[data-tab=outcome]');await has('#extra','0 из 16');await has('#results','72');
   await p.click('[data-arm=review]');await p.click('[data-line=c1]');await has('#results','330');await overflow();await shot('outcome');
   await p.click('[data-tab=price]');await has('#economy','17,1%');await has('#economy','оставить');
   await p.locator('#likelihood').evaluate(e=>{e.value=50;e.dispatchEvent(new Event('input'))});await has('#economy','измерить');await overflow();
   await p.click('[data-tab=harness]');await has('#about','Qwen');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
