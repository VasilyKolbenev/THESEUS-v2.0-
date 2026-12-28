"""Playback. Extra batches after 10456 stay separate, with the accepted rule."""
from random import Random
from . import vault69 as v,review69,future69
from .life65 import dump,save,read,sha,check,digest

def offline(root,tail=()):
    page,js,css=[(root/'web'/('cedar69.'+k)).read_text('utf-8') for k in ('html','js','css')]
    entries=[read(root/'results/cedar69'/(f+'.json')) for f in ('play','audit','replicas')]
    entries[0]['tape'].extend(tail)
    code='window.CEDAR69='+dump(entries).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar69.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar69.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()

def extend(n=1,show=False,base=None):
    check(type(n) is int and 1<=n<=32,'bounded continuation')
    root=v.ROOT
    lock,players=review69.decide()
    folder=root/'runtime/cedar69' if base is None else base
    p=review69.plan()
    z=read(v.STOP)
    f=v.snapshot(10456)
    check(sha(f)==z['snapshots']['10456'],'checkpoint')
    ck=read(f)
    s,parent,receipt=ck['state'],ck['parent'],ck['receipt']
    check(parent==z['head']==sha(v.frame(1248)),'head')
    check(digest(s)==read(v.frame(1248))['state'],'state')
    check(s['revision']['source']==sha(v.LOCK),'decision')
    files=sorted(folder.glob('batch-*.json'))
    tail=[]
    for j in range(len(files)+n):
        t=1249+j
        rng=Random(p['seed']+t*16793)
        case=dict(phase='extra',panel=[int(rng.random()<.25) for k in range(4)],seed=rng.getrandbits(52),depth=2)
        row,receipt=future69.batch(s,case,parent,receipt,players['main'])
        f=folder/f'batch-{t:08}.json'
        if j<len(files):check(f==files[j] and read(f)==row,'damaged life')
        else:save(f,row)
        parent=sha(f)
        a=row['intent']
        now=v.cost(a['action'],row['prices']['2'],a['left'])
        tail.append(dict(t=t,x=a['x'],phase='extra',depth=2,arms=dict(main=now),items=row['items'],checks=row['checks']))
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
    print(extend(1,'--open' in sys.argv))
