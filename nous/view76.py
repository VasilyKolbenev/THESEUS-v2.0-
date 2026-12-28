"""Read-only local dashboard. No model is called from the browser."""
from .life65 import dump,read,sha,check
def offline(root):
    page,js,css=[(root/'web'/('cedar76.'+k)).read_text('utf-8') for k in ('html','js','css')]
    d=root/'results/cedar76'
    data=[read(d/(f+'.json')) for f in ('play','plan','bridge/closed')]
    check(read(d/'closed.json')['play']==sha(d/'play.json'),'main')
    check(data[0]['plan']==sha(d/'plan.json'),'plan')
    check(read(d/'bridge/plan.json')['parent']==sha(d/'closed.json'),'after')
    check(data[2]['plan']==sha(d/'bridge/plan.json'),'bridge')
    code='window.CEDAR76='+dump(data).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar76.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar76.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()
