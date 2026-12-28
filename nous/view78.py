"""One source of data for the HTTP and file viewers."""
from .life65 import dump,read,sha,check

def snapshot(root):
    d=root/'results'/'cedar78'
    f=d/'view.json'
    check(sha(f)==read(d/'closed.json')['view'],'view mismatch')
    return read(f)

def offline(root):
    page,js,css=[(root/'web'/('cedar78.'+k)).read_text('utf-8') for k in ('html','js','css')]
    data=snapshot(root)
    code='window.CEDAR78='+dump(data).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar78.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar78.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()
