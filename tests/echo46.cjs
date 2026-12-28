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
   await p.goto(process.argv[2]||pathToFileURL(path.resolve('NOUS-46.html')).href);
   await p.waitForSelector('#twins article');
   const overflow=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await overflow();
   if(process.env.SHOT46)await p.screenshot({path:'test'+w+'.png',fullPage:true});
   const has=async(id,s)=>assert((await p.textContent('#'+id)).includes(s),id+' / '+s);
   await has('twins','12814');await has('twins','72345');await has('full','Поможет'.toLowerCase());
   await p.evaluate(()=>{
    let keys=new Set();
    const press=(box,id)=>document.querySelector('#'+box+' [data-id="'+id+'"]').click();
    for(const s of [0,1,2])for(const m of ['S','T'])for(const l of ['high','low','hidden']){
      press('scene',s);press('model',m);press('mode',l);
      document.querySelectorAll('#twins .tiny span').forEach(e=>keys.add(e.textContent));
      if(document.querySelector('#full').textContent.includes('undefined'))throw Error('missing screen');
    }
    if(keys.size!==36)throw Error('participants '+keys.size);
   });
   await p.click('[data-page=proof]');await overflow();
   assert(await p.locator('#reveal').isHidden());
   await p.click('#guess [data-id="0"]');await has('feedback','Верно');
   await has('plain','ошибка');await has('check','1,2 1,2');await overflow();
   if(process.env.SHOT46)await p.screenshot({path:'proof'+w+'.png',fullPage:true});
   await p.evaluate(()=>{
    const keys=new Set();
    const press=(box,id)=>document.querySelector('#'+box+' [data-id="'+id+'"]').click();
    for(const s of [0,1,2])for(const k of ['double','different','both','early','late']){
      press('probe',s);press('types',k);
      if(!document.querySelector('#reveal').hidden)throw Error('exposed');
      press('guess','?');
      document.querySelectorAll('#reveal small').forEach(e=>keys.add(e.textContent));
    }
    if(keys.size!==30)throw Error('checks '+keys.size);
   });
   await p.click('[data-page=results]');await overflow();await has('total','21 из 36');
   await p.click('#filters [data-id=T]');await has('total','10 из 18');
   assert.equal(await p.locator('#grid tr').count(),9);
   await p.click('#grid button >> nth=0');await has('twins','80400');
   await p.click('[data-page=core]');await p.click('#cl [data-id=hidden]');await overflow();await has('kernel','На экране —');
   assert.deepEqual(errors,[]);assert.equal(await p.textContent('#error'),'');
   await p.close();console.log(w,'OK');
 }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
