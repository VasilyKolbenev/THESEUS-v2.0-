const {chromium}=require(process.env.MP_PLAYWRIGHT||'playwright')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.MP_CHROME||undefined,headless:true,args:['--disable-background-networking']})
 try{
  for(const [width,height] of [[1440,930],[390,844]]){
   const p=await b.newPage({viewport:{width,height}})
   p.on('pageerror',e=>console.error(e));p.on('console',e=>{if(e.type()==='error')console.error(e.text())})
   await p.goto('http://127.0.0.1:8765/atlas')
   await p.waitForSelector('#busy',{state:'hidden',timeout:7000})
   await p.waitForTimeout(500)
   await p.screenshot({path:'runtime/preview-atlas-'+width+'.png',fullPage:true})
   await p.click('#country');await p.waitForTimeout(500)
   await p.screenshot({path:'runtime/all-atlas-'+width+'.png'})
   await p.close()
  }
 }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
