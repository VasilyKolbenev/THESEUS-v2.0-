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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-54.html')).href);
   await p.waitForSelector('#timeline .central strong');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const shot=async n=>{if(process.env.SHOT54)await p.screenshot({path:n+w+'.png',fullPage:true})};
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);



   await shot('round');
   await has('timeline','Новый наблюдатель');await has('timeline','5 из 5');
   await p.click('#run');await has('timeline','Открытие сети');await p.click('#run');
   for(let i=0;i<8;i++){
     await p.click('#steps [data-id="'+i+'"]');
     await has('timeline','Вахта 0'+i);
     assert.equal(await p.locator('.post.lit').count(),i?2:4);
     await overflow();
   }
   await p.click('[data-page=echo]');await has('test','3/4');await shot('echo');await overflow();
   await p.click('#air [data-id="1"]');await has('test','0/4');
   await p.click('#truth [data-id="H"]');await has('test','3/4');
   await p.click('#air [data-id="2"]');await has('test','4/4');
   await p.click('[data-page=fork]');await has('routes','4 из 4');
   await p.click('#forks [data-id=off]');await has('routes','2 из 4');
   await p.click('[data-cell=aa]');await has('example','Чужая');await overflow();
   await p.click('[data-page=tech]');await has('method','28/28');await has('method','26/28');await overflow();
   await p.click('[data-page=log]');let n=0;
   for(const name of ['main','side','back','echo']){
     await p.click('#filter [data-id='+name+']');
     await p.locator('#list summary').first().click();await overflow();
     n+=await p.locator('#list details').count();
     assert(!/undefined|NaN/.test(await p.textContent('#list')));
   }
   assert.equal(n,105);
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
