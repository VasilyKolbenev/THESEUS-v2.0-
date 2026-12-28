"""Playback and bounded extension, never recalibrates on test data."""
from . import cedar67 as run,rethink67 as b,fair67
from .life65 import dump,save,read,sha,check,digest
from random import Random

def offline(root,tail=()):
    page,js,css=[(root/'web'/('cedar67.'+k)).read_text('utf-8') for k in ('html','js','css')]
    entries=[read(root/'results/cedar67'/(f+'.json')) for f in ('play','second/closed','second/fair','second/last/closed','second/last/arithmetic')]
    entries[0]['rows'].extend(tail)
    code='window.CEDAR67='+dump(entries).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar67.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar67.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()

def extend(n,show=False,base=None):
    check(type(n) is int and 1<=n<=256,'bounded continuation')
    root=run.ROOT
    folder=root/'runtime/cedar67' if base is None else base
    p=run.plan()
    z=read(run.STOP)
    f=run.snapshot(472)
    check(sha(f)==z['snapshots']['472'],'checkpoint')
    ck=read(f)
    s,parent,receipt=ck['state'],ck['parent'],ck['receipt']
    check(parent==z['head']==sha(run.frame(472)),'head')
    check(digest(s)==read(run.frame(472))['state'],'state')
    items=sorted(folder.glob('tick-*.json'))
    tail=[]
    for j in range(len(items)+n):
        i=473+j
        rng=Random(p['seed']+i*16793)
        spec=dict(p['cases'][-1],mode=rng.choice('NWVM'),seed=rng.getrandbits(52),live=bool(rng.randrange(2)))
        row,receipt=run.tick(s,spec,parent,receipt)
        f=folder/f'tick-{i:08}.json'
        if j<len(items):check(f==items[j] and read(f)==row,'damaged life')
        else:save(f,row)
        parent=sha(f)
        tail.append(row)
    f=folder/f'view-{s["age"]}.html'
    data=offline(root,tail)
    if f.exists():check(f.read_bytes()==data,'viewer changed')
    else:
        with f.open('xb') as stream:stream.write(data)
    if show:
        import webbrowser
        webbrowser.open(f.resolve().as_uri())
    return f

if __name__=='__main__':
    import sys
    print(extend(8,'--open' in sys.argv))
