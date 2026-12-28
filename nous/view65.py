"""One-file offline viewer and bounded continuation of the canonical branch."""
import json
from pathlib import Path
from . import life65 as lab

def offline(root,tail=()):
    page,js,css=[(root/'web'/('noetic65.'+k)).read_text('utf-8') for k in ('html','js','css')]
    data=lab.read(root/'results/life65/play.json')
    data['rows'].extend(tail)
    control=lab.read(root/'results/life65/audit.json')
    code='window.LIFE65='+lab.dump(data).decode()+';window.AUDIT65='+lab.dump(control).decode()+';'
    if '</script' in (code+js).lower():raise ValueError('unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/noetic65.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/noetic65.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()

def extend(n,show=False):
    lab.resume(n)
    folder=lab.ROOT/'runtime/noetic5'
    tail=[lab.read(f) for f in sorted(folder.glob('tick-*.json'))]
    f=folder/('life-'+str(168+len(tail))+'.html')
    data=offline(lab.ROOT,tail)
    if f.exists():lab.check(f.read_bytes()==data,'viewer changed')
    else:
        with f.open('xb') as stream:stream.write(data)
    if show:
        import webbrowser
        webbrowser.open(f.resolve().as_uri())
    return f

if __name__=='__main__':
    import sys
    print(extend(8,'--open' in sys.argv))
