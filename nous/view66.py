"""Playback and bounded continuation. No changes to the first 360 ticks."""
from . import cedar66 as life
from .life65 import dump,save,read,sha,check
from random import Random

def offline(root,tail=()):
    page,js,css=[(root/'web'/('cedar66.'+k)).read_text('utf-8') for k in ('html','js','css')]
    entries=[read(root/'results/cedar66'/(k+'.json')) for k in ('play','replicas','pool')]
    entries[0]['rows'].extend(tail)
    code='window.CEDAR66='+dump(entries).decode()+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar66.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar66.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()

def extend(n,show=False,base=None):
    check(type(n) is int and 1<=n<=256,'bounded continuation')
    root=life.ROOT
    folder=root/'runtime/cedar66' if base is None else base
    plan=life.plan()
    z=read(life.STOP)
    check(z['snapshots']['360']==sha(life.snapshot(360)),'checkpoint')
    ck=read(life.snapshot(360))
    s,parent,receipt=ck['state'],ck['parent'],ck['receipt']
    check(parent==z['head']==sha(life.frame(360)),'head')
    check(life.digest(s)==read(life.frame(360))['state'],'state')
    items=sorted(folder.glob('tick-*.json'))
    tail=[]
    for j in range(len(items)+n):
        i=361+j
        rng=Random(plan['seed']+i*16793)
        spec=dict(plan['cases'][-1],mode=rng.choice('NWVM'),seed=rng.getrandbits(52),
                  phase=4,live=bool(rng.randrange(2)))
        row,receipt=life.tick(s,spec,parent,receipt)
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
