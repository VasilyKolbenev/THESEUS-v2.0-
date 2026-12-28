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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-43.html')).href);
   await p.waitForSelector('.pick');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   assert((await p.textContent('#full')).includes('G АБВ'));
   if(process.env.SHOT43)await p.screenshot({path:'test'+w+'.png',fullPage:true});
   await p.click('[data-example="2"]');
   assert((await p.textContent('#step')).includes('ААВ'));
   await p.click('[data-page=trace]');await overflow();
   assert.equal(await p.locator('#match button').count(),3);
   assert.equal(await p.locator('.diff').count(),0);
   if(process.env.SHOT43)await p.screenshot({path:'curve'+w+'.png',fullPage:true});
   await p.click('#clear');await p.click('[data-add="А"]');
   assert((await p.locator('.diff').count())>0);
   await p.click('[data-line=b]');await overflow();
   assert.equal(await p.locator('#match button').count(),44);
   for(const l of ['b','a']){
     await p.click('[data-line='+l+']');
     await p.evaluate(()=>{
       for(let i=0;i<document.querySelectorAll('#match button').length;i++){
         document.querySelectorAll('#match button')[i].click();
         if(document.querySelectorAll('.diff').length)throw Error('wrong panel');
       }
     });
   }
   await p.click('[data-page=results]');await overflow();
   assert.equal(await p.locator('#counts tr').count(),9);
   await p.click('[data-a=F]');await p.click('#list details:first-child summary');await overflow();
   assert.equal(await p.locator('#list details').count(),4);
   await p.click('[data-set=cue]');await overflow();
   assert.equal(await p.locator('#counts tr').count(),4);
   await p.click('[data-page=core]');await overflow();
   assert.deepEqual(errors,[]);
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
