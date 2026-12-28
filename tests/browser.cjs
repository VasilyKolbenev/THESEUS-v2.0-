// Optional UI test, always against the disposable demo database.
const assert=require('node:assert/strict')
const {chromium}=require(process.env.MP_PLAYWRIGHT||'playwright')
const host='http://127.0.0.1:8765'
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.MP_CHROME||undefined,headless:true,args:['--disable-background-networking']})
 try{
  for(const width of [1420,390]){
   const page=await b.newPage({viewport:{width,height:1024},acceptDownloads:true})
   const errors=[]
   page.on('pageerror',err=>errors.push(err.message))
   await page.route('**/*',r=>r.request().url().startsWith(host+'/')?r.continue():r.abort())
   await page.goto(host)
   const checkWidth=()=>page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)
   const mutate=async action=>{
     const done=page.waitForResponse(r=>r.url()===host+'/act')
     await action()
     const r=await done
     assert.equal(r.status(),200)
     const s=await r.json()
     await page.locator('#many:enabled').waitFor({timeout:3000})
     return s
   }
   const click=id=>mutate(()=>page.locator('#'+id).click())
   await page.locator('#many:enabled').waitFor({timeout:3000})
   const init=await click("new")
   assert.equal(init.mind.steps,0)
   assert.ok(await checkWidth())
   const trained=await click("many")
   assert.equal(trained.model.likely,"mirror")
   assert.equal(trained.next.command,-trained.next.cue)
   const reset=await click("reboot")
   assert.ok(reset.restart.different_process&&reset.restart.same_state&&reset.restart.same_decision)
   assert.notEqual(reset.pid,trained.pid)
   assert.deepEqual(reset.mind,trained.mind)
   assert.ok(await checkWidth())
   await page.screenshot({path:'runtime/screen-'+width+'.png',fullPage:true})
   const alt=await mutate(()=>page.selectOption('#mode','direct'))
   assert.deepEqual(alt.mind,trained.mind)
   const switched=await click('many')
   assert.equal(switched.model.likely,'direct')
   const fresh=await click('new')
   assert.notEqual(switched.mind.identity,fresh.mind.identity)
   const old=await mutate(()=>page.selectOption('#identity',switched.mind.identity))
   assert.deepEqual(old.mind,switched.mind)
   await page.reload()
   await page.locator('#many:enabled').waitFor({timeout:3000})
   assert.equal(await page.inputValue('#identity'),old.mind.identity)
   await page.click('[data-tab="log"]')
   assert.equal(await page.locator('.logline').count(),24)
   assert.ok(await checkWidth())
   const archive=await (await page.request.get(host+'/history.json')).json()
   assert.equal(archive.events.length,48)
   await page.click('[data-tab="tests"]')
   await page.locator('.bench').waitFor({timeout:3000})
   assert.ok(await checkWidth())
   assert.deepEqual(errors,[])
   console.log(width,'passed',trained.pid,reset.pid,old.mind.steps)
   await page.close()
  }
 } finally {await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
