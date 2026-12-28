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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-47.html')).href);
   await p.waitForSelector('#part article');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   if(process.env.SHOT47)await p.screenshot({path:'test'+w+'.png',fullPage:true});
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await has('part','61477');await has('responses','недостоверна');
   await p.click('#screens > details > summary');await p.click('#screens details details summary >> nth=0');await overflow();
   await p.evaluate(()=>{
     const click=(box,k)=>document.querySelector('#'+box+' [data-id="'+k+'"]').click();
     const keys=new Set();
     for(const m of ['T','S'])for(const line of ['S0','T0','S1','T1','T2','S2'])for(const arm of ['same','memory','total']){
       click('model',m);click('bio',line);click('arms',arm);
       keys.add(document.querySelector('#part .token').textContent.split(' / ')[1]);
       if(document.querySelector('#station').textContent.includes('undefined'))throw Error('missing');
       if(document.querySelectorAll('#screens details details').length!==5)throw Error('screens');
     }
     if(keys.size!==36)throw Error('sessions');
   });
   await p.click('[data-page=twins]');await overflow();
   for(const k of ['F','I','0']){
     await p.click('#act [data-id="'+k+'"]');await p.click('#guess [data-id=both]');await has('feedback','Верно');
     const pair=await p.locator('#duo article').allTextContents();
     assert.equal(pair[0].slice(10).trim(),pair[1].slice(11).trim());
   }
   await p.click('[data-page=proof]');await overflow();
   for(const [k,v] of Object.entries({flag:18,two:26,three:30,presses:28,trace:24,both:30})){
      await p.click('#modes [data-id="'+k+'"]');await has('coverage',v+' из 30');
      assert.equal(await p.locator('#matrix button').count(),30);
      assert.equal(await p.locator('#matrix .collision').count(),30-v);
      await p.click('#matrix [data-x=S0][data-y=T1]');await has('coverage','S0 получает память T1');
      if(process.env.SHOT47&&k==='two')await p.screenshot({path:'coverage'+w+'.png',fullPage:true});
   }
   await p.click('[data-page=results]');await overflow();await has('stats','6/12');
   assert.equal(await p.locator('#grid tr').count(),36);
   await p.click('#filters [data-id=T]');await has('stats','7/18');
   assert.equal(await p.locator('#grid tr').count(),18);
   await p.click('#grid [data-key="16655"]');await has('part','16655');await overflow();
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
