"""Read-only local dashboard. No model is called from the browser."""
from .life65 import dump,read,sha,check
def offline(root):
    page,js,css=[(root/'web'/('cedar75.'+k)).read_text('utf-8') for k in ('html','js','css')]
    d=root/'results/cedar75'
    data=[read(d/(f+'.json')) for f in ('play','contrast','history/closed','history/opened','history/local-opened')]
    check(read(d/'closed.json')['play']==sha(d/'play.json'),'main')
    check(read(d/'contrast-plan.json')['parent']==sha(d/'closed.json'),'after')
    check(data[1]['plan']==sha(d/'contrast-plan.json'),'extra')
    check(data[2]['plan']==sha(d/'history/plan.json'),'history')
    code='window.CEDAR75='+dump(data).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar75.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar75.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()
