"""Self-contained read-only lab. Live biography #70 stays on its original timeline."""
from .life65 import dump,read,check,sha
def offline(root):
    page,js,css=[(root/'web'/('cedar71.'+k)).read_text('utf-8') for k in ('html','js','css')]
    entries=[read(root/'results/cedar71'/(f+'.json')) for f in ('final','controls')]
    check(entries[1]['parent']==sha(root/'results/cedar71/final.json'),'control source')
    code='window.CEDAR71='+dump(entries).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar71.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar71.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()
