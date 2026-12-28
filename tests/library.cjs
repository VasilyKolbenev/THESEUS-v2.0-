const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {chromium}=require(process.env.MP_PLAYWRIGHT||'playwright')
const host='http://127.0.0.1:8764'
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.MP_CHROME||undefined,headless:true,args:['--disable-background-networking']})
 try {
  for(const [width,url] of [[1370,host+'/research/Start.html'],[390,pathToFileURL('research/Start.html').href]]){
   const page=await b.newPage({viewport:{width,height:960}})
   const errors=[]
   page.on('pageerror',err=>errors.push(err.message))
   page.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text())})
   await page.route('**/*',r=>/^(file:\/\/|http:\/\/127\.0\.0\.1:8764\/)/.test(r.request().url())?r.continue():r.abort())
   await page.goto(url)
   const fit=async()=>assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
   await fit()
   assert.equal(await page.locator('article section').count(),11)
   assert.equal(await page.locator('article a[href^="https:"]').count()>65,true)
   await page.screenshot({path:'runtime/reader-'+width+'.png'})
   await page.locator('.counts a[href="#lancet"]').click()
   await page.waitForSelector('#rows .item')
   assert.match(await page.locator('#status').innerText(),/106/)
   await page.fill('#query','van lommel')
   assert.equal(await page.locator('#rows .item').count(),1)
   await page.click('#clear')
   assert.match(await page.locator('#status').innerText(),/3335/)
   await page.selectOption('#scope','cited')
   assert.match(await page.locator('#status').innerText(),/57/)
   await page.selectOption('#scope','flag')
   assert.equal(await page.locator('#rows .alert').count(),6)
   await page.click('#clear')
   await page.selectOption('#topic','lucid')
   assert.match(await page.locator('#status').innerText(),/80/)
   await page.click('#next')
   assert.match(await page.locator('#counter').innerText(),/2 \/ 4/)
   await fit()
   await page.click('#prev')
   await page.click('#clear')
   await page.fill('#query','42719279')
   assert.equal(await page.locator('#rows .item').count(),1)
   await page.locator('#openReview').click()
   await page.locator('#review').waitFor({state:'visible'})
   if(width<800)await page.locator('summary').click()
   await page.locator('a[href="#s8"]').click()
   await fit()
   assert.deepEqual(errors,[])
   console.log(width,'OK')
   if(url.startsWith(host)){
    for (const relative of await page.locator('article a:not([href^="https:"])').evaluateAll(nodes=>nodes.map(el=>el.href))){
      assert.equal(new URL(relative).origin,host)
      assert.ok((await page.request.get(relative)).ok(),relative)
    }
    assert.equal((await page.request.get(host+'/runtime/nous.sqlite')).status(),404)
    assert.equal((await page.request.get(host+'/research/reader.template.html')).status(),404)
   }
   await page.close()
  }
 } finally { await b.close() }
})().catch(err=>{console.error(err);process.exitCode=1})
