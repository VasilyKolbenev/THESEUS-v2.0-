"""Read-only local dashboard. No model is called from the browser."""
from .life65 import dump,read,sha,check
def offline(root):
    page,js,css=[(root/'web'/('cedar72.'+k)).read_text('utf-8') for k in ('html','js','css')]
    d=root/'results/cedar72'
    data=[read(d/(f+'.json')) for f in ('play','contrast')]
    check(read(d/'closed.json')['play']==sha(d/'play.json'),'main')
    check(read(d/'contrast-plan.json')['parent']==sha(d/'closed.json'),'after')
    check(data[1]['plan']==sha(d/'contrast-plan.json'),'extra')
    code='window.CEDAR72='+dump(data).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar72.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar72.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()
