const assert=require('assert').strict, path=require('path'), {pathToFileURL}=require('url');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','playwright'));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 try{
 for(const [w,h] of [[1370,1020],[390,844]]){
   const p=await browser.newPage({viewport:{width:w,height:h}});
   p.setDefaultTimeout(4500);
   const errors=[];
   p.on('pageerror',err=>errors.push(String(err)));
   p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-4.html')).href);
   await p.waitForSelector('#plot svg');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   const stamps=()=>p.locator('#duo .stamp').allTextContents();
   assert.deepEqual(await stamps(),Array(3).fill("t = 1,430"));
   if(process.env.SHOT4)await p.screenshot({path:'test'+w+'.png',fullPage:true});
   await p.check('#flip');
   assert.deepEqual(await stamps(),['Без запроса','Без запроса','t = 1,430']);
   await p.check('#blank');
   assert.deepEqual(await stamps(),Array(3).fill("Без запроса"));
   await p.click('#reset');
   await p.evaluate(()=>{
     const k=document.querySelector('#k'),f=document.querySelector('#flip');
     for(let i=0;i<17;i++)for(let v=0;v<=1;v++){
       k.value=i;f.checked=!!v;k.dispatchEvent(new Event('input'));
       const texts=Array.from(document.querySelectorAll('#duo .stamp'),t=>t.textContent);
       if(texts[0]!==texts[1]||texts[0].startsWith('t')!==((v?16-i:i)>=10))throw Error('wrong time');
     }
   });
   await p.click('#play');await p.click('#play');await p.click('#reset');
   await p.click('[data-page=proof]');await overflow();
   assert((await p.innerText('#metric')).includes('21,7'));
   await p.click('#reverse');assert((await p.innerText('#metric')).includes('36,0'));
   assert.equal(await p.locator('#counts tr').count(),6);
   await p.click('[data-page=gates]');await overflow();assert.equal(await p.locator('details').count(),6);
   await p.click('details:nth-child(4) summary');
   await p.click('[data-page=code]');await overflow();
   await p.click('[data-page=twin]');await p.waitForSelector('#plot svg');
   assert.deepEqual(errors,[]);
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
