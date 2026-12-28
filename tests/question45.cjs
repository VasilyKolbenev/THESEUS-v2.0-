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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-45.html')).href);
   await p.waitForSelector('#start .plot');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   if(process.env.SHOT45)await p.screenshot({path:'test'+w+'.png',fullPage:true});
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await has('start','синхронно');await has('end','31162');await has('verdict','Совпало');
   await p.click('#scenes [data-id="1"]');await has('end','26953');await has('verdict','Другой тип');
   await p.click('#branches [data-id=off]');await has('end','63596');
   await p.click('#branches [data-id=swap]');await p.click('#authors [data-id=T1]');await overflow();
   await p.evaluate(()=>{
     const press=(box,id)=>document.querySelector('#'+box+' [data-id="'+id+'"]').click();
     const ids=box=>[...document.querySelectorAll('#'+box+' button')].map(e=>e.dataset.id);
     let c=0;
     for(const a of ids('authors'))for(const s of ids('scenes'))for(const r of ids('reps')){
       press('authors',a);press('scenes',s);press('reps',r);
       for(const k of ids('branches')){
         press('branches',k);c++;
         if(document.querySelector('#full').textContent.includes('undefined')||document.querySelectorAll('#four button').length!==4)throw Error('wrong screen');
       }
       for(const k of ids('km'))press('km',k);
     }
     if(c!==168)throw Error('case count '+c);
   });
   await p.click('[data-page=noise]');await overflow();
   await has('clean','33621');await has('noisy','26953');await has('comp','0 → 6');
   if(process.env.SHOT45)await p.screenshot({path:'noise'+w+'.png',fullPage:true});
   await p.evaluate(()=>{
     const press=(box,id)=>document.querySelector('#'+box+' [data-id="'+id+'"]').click();
     const keys=new Set();
     for(const s of [0,1])for(const m of ['S','T'])for(const r of [0,1])for(const a of [1,2]){
       press('ns',s);press('nm',m);press('nr',r);press('na',a);
       for(const id of ['clean','noisy'])keys.add(document.querySelector('#'+id+' .facts span').textContent);
     }
     if(keys.size!==32)throw Error('missing controls');
   });
   await p.click('[data-page=results]');await overflow();await has('summary','11 совпадений');
   await p.click('[data-arm=cross]');assert.equal(await p.locator('#matrix button').count(),24);
   await p.click('#matrix button >> nth=0');await has('end','Terra');
   await p.click('[data-page=core]');await overflow();
   await p.click('#km [data-id=off]');await p.click('#jump');await has('comment','нулевые');
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
