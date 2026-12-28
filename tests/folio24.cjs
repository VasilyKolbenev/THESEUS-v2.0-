const assert=require('node:assert/strict')
const {chromium}=require(process.env.MP_PLAYWRIGHT||'playwright')
const host='http://127.0.0.1:'+(process.env.NOUS_PORT||'8765')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.MP_CHROME||undefined,headless:true,args:['--disable-background-networking']})
 try{
  for(const width of [1440,390]){
   const page=await b.newPage({viewport:{width,height:width===1440?930:844}})
   const errors=[]
   page.on('pageerror',err=>errors.push(err.message))
   page.on('response',r=>{if(r.status()>=400)errors.push(r.url()+' '+r.status())})
   await page.route('**/*',r=>r.request().url().startsWith(host+'/')?r.continue():r.abort())
   const state=async()=>await (await page.request.get(host+'/state')).json()
   const before=await state()
   const ready=async()=>{await page.waitForSelector('#busy',{state:'hidden',timeout:12000});await page.waitForTimeout(140)}
   const fit=async()=>assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow '+width)
   const click=sel=>page.click(sel,{timeout:3500})
   const txt=sel=>page.innerText(sel)
   const shot=async n=>{await page.waitForTimeout(700);await page.screenshot({path:'runtime/folio24-'+n+'-'+width+'.png'})}
   await page.goto(host+'/folio24#id=3')
   await ready();await fit()
   assert.match(await txt('#city'),/Екатеринбург/)
   assert.match(await txt('.artifact'),/Что сохранится к утру/)
   await shot('main')
   await click('#play')
   await page.waitForFunction(()=>document.querySelector('[data-year="1"]').getAttribute('aria-pressed')==='true',null,{timeout:5500})
   await click('#play')
   assert.match(await txt('.artifact'),/Папка городской хроники/)
   const data=await (await page.request.get(host+'/results/folio24/play.json')).json()
   for(const h of ['event','plain']){
    await page.selectOption('#prior',h)
    for(const [k,c] of data.cities.entries()){
     await click('[data-city="'+k+'"]')
     assert.equal(await txt('#city'),c.name)
     for(const [j,y] of c[h].years.entries()){
       await click('[data-year="'+j+'"]')
       if(y.personal)assert.ok((await txt('.artifact')).includes(y.personal['предмет']))
       assert.ok((await txt('#year')).includes(y.action.caption))
       await fit()
     }
     for(const [arm,r] of Object.entries(c[h].tests)){
      await page.selectOption('#arm',arm)
      await fit()
      assert.deepEqual(await page.locator('#result em').allTextContents(),[...r.album.огни,...r.album.лента,...r.response.огни,...r.response.лента])
      assert.equal(await page.locator('.verdict.accurate').count(),+r.both)
      assert.ok((await page.textContent('#contents')).includes(r.caption))
     }
    }
   }
   await page.goto(host+'/folio24#id=3&arm=book&y=13')
   await page.reload()
   await ready()
   assert.match(await txt('#result'),/подмены повторены/)
   await click('#materials summary')
   assert.match(await txt('#contents'),/Блокнот наблюдений/)
   await fit()
   await click('[data-arm="kept"]')
   assert.match(await txt('#result'),/Оба порядка восстановлены/)
   await click('#repeat summary')
   await click('#again details:first-of-type summary')
   await fit()
   await shot('pairs')
   await page.goto(host+'/')
   assert.equal(await page.locator('a[href="/folio24"]').count(),1)
   await fit()
   assert.deepEqual(errors,[])
   const after=await state()
   assert.equal(before.revision,after.revision)
   assert.equal(before.mind.steps,after.mind.steps)
   console.log('Folio24 OK',width)
   await page.close()
  }
 } finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
