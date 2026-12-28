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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-44.html')).href);
   await p.waitForSelector('.sky');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   if(process.env.SHOT44)await p.screenshot({path:'test'+w+'.png',fullPage:true});
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await has('choice','Сад');await has('full','согласованы');
   await p.click('#branch [data-id=off]');await has('choice','Озеро');
   await p.click('#branch [data-id=swap]');await has('choice','Башня');
   await p.click('#branch [data-id=card]');await has('card','2T');
   await p.click('#frames [data-id="1"]');assert.equal(await p.locator('#branch button').count(),5);
   await p.click('#lines [data-id=T0]');await has('goal','не записан');await overflow();
   await p.click('#lines [data-id=S0]');await p.click('#more');await overflow();
   await p.click('#controls [data-id="4"]');await has('command','Закрепляю фокус');
   await p.click('#authors [data-id=T2]');await has('trialout','0 из 5');
   await p.click('#back');await overflow();
   await p.evaluate(()=>{
     let c=0;
     for(const id of ['S0','S1','S2','S3','T0','T1','T2','T3']){
       const press=(box,id)=>document.querySelector('#'+box+' [data-id="'+id+'"]').click();
       press('lines',id);
       for(const f of [0,1]){
         press('frames',f);
         for(const mode of [...document.querySelectorAll('#branch button')].map(e=>e.dataset.id)){
           press('branch',mode);c++;
           if(document.querySelectorAll('.sky.focus').length!==1||document.querySelector('#full').textContent.includes('undefined'))throw Error('wrong screen');
         }
       }
     }
     if(c!==85)throw Error('case count '+c);
   });
   await p.click('[data-page=results]');await overflow();await has('highlight','10 из 14');
   await p.click('[data-case=card]');assert.equal(await p.locator('#list details').count(),7);
   await p.click('#filters [data-id=b]');assert.equal(await p.locator('#counts tr').count(),5);
   await p.click('#filters [data-id=T]');await p.click('[data-case=own]');
   assert.equal(await p.locator('#list details').count(),6);
   await p.click('#list details:first-child summary');await overflow();
   await p.click('#list details:first-child button');await has('goal','Сад');
   await p.click('[data-page=core]');await overflow();
   const text=await p.textContent('#same');await p.click('#methods [data-id=K]');
   await has('cfout','Совпало');assert.equal(await p.textContent('#same'),text);
   assert.deepEqual(errors,[]);await has('error','');assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
