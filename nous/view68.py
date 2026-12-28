"""Playback and optional out-of-sample continuation with the committed policy."""
from random import Random
from . import cedar68 as r,measure68 as m,lens68
from .life65 import dump,save,read,sha,check,digest

def offline(root,tail=()):
    page,js,css=[(root/'web'/('cedar68.'+k)).read_text('utf-8') for k in ('html','js','css')]
    entries=[read(root/'results/cedar68'/(f+'.json')) for f in ('play','lens','replicas')]
    d,lens,_=entries
    for a,items,checks,detail in tail:
        d['tape'].append(a)
        d['items'].append(items)
        d['checks'].append(checks)
        lens['details'].append(detail)
    code='window.CEDAR68='+dump(entries).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar68.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar68.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()

def extend(n=1,show=False,base=None):
    check(type(n) is int and 1<=n<=32,'bounded continuation')
    r.programs()
    from .sol68 import choose
    root=r.ROOT
    folder=root/'runtime/cedar68' if base is None else base
    p=r.plan()
    z=read(r.STOP)
    f=m.snapshot(6360)
    check(sha(f)==z['snapshots']['6360'],'checkpoint')
    ck=read(f)
    s,parent,receipt=ck['state'],ck['parent'],ck['receipt']
    check(parent==z['head']==sha(m.frame(736)),'head')
    check(digest(s)==read(m.frame(736))['state'],'state')
    items=sorted(folder.glob('batch-*.json'))
    tail=[]
    for j in range(len(items)+n):
        t=737+j
        rng=Random(p['seed']+t*16793)
        case=dict(phase='extra',panel=[int(rng.random()<.25) for k in range(4)],seed=rng.getrandbits(52),depth=2)
        h=s['monitor']['history']
        grid=lens68.pack([r.decision(choose,h,x,t) for x in lens68.GRID])
        row,receipt=r.batch(s,case,parent,receipt,choose)
        f=folder/f'batch-{t:08}.json'
        if j<len(items):check(f==items[j] and read(f)==row,'damaged life')
        else:save(f,row)
        parent=sha(f)
        intent=row['intent']
        a=dict(t=t,x=case['panel'],phase='extra',strict=False,depth=2,pay=row['prices']['2'],
               actions=dict(sol=intent['action']),left=dict(sol=intent['left']))
        tail.append((a,row['items'],row['checks'],dict(maps=dict(sol=grid))))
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
