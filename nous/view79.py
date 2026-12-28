"""One source of data for the HTTP and file viewers."""
from .life65 import dump,read,sha,check,save
from . import station79 as s, measure79 as m, local79 as local, archive79 as ar, control79 as control
import sol79,format79

def projection(write=False):
    z=ar.plan()
    v=s.ancestry()
    seed=z['seeds'][0]
    localdata=local.run()
    results={'local':localdata['details']}
    hashes={'plan':sha(s.PLAN),'local':sha(local.LOCAL/'closed.json'),
        'controls':sha(s.ROOT/'nous/control79.py'),'render':sha(s.ROOT/'nous/view79.py')}
    stamp=localdata['at']
    if (sol79.BASE/'closed.json').exists():
        data=sol79.run()
        results['sol']=data['details']
        stamp=max(stamp,data['at'])
        hashes['sol']=sha(sol79.BASE/'closed.json')
    controls={i:control.reference(i,line,s.outcomes(seed,i,line)) for i,line in v.items()}
    fmt=format79.trial()
    hashes['format']=sha(format79.OUT/'closed.json')
    stamp=max(stamp,fmt['at'])
    content=dict(models=results,controls=controls,price=control.price(),totals=localdata['totals'],age=30047+21*8*24,
        reading=dict(before=fmt['before'],after=fmt['hit']))
    f=s.OUT/'view.json'
    if write:save(f,content)
    check(read(f)==content,'projection')
    ar.stamp(s.OUT/'closed.json',dict(parent=hashes,view=sha(f)),stamp,write)
    return content

def verify():
    d=projection()
    check((s.ROOT/'NOUS-79.html').read_bytes()==offline(s.ROOT),'viewer')
    print('OK',sorted(d['models']),sha(s.OUT/'closed.json'))

def snapshot(root):
    d=root/'results'/'cedar79'
    f=d/'view.json'
    check(sha(f)==read(d/'closed.json')['view'],'view mismatch')
    return read(f)

def offline(root):
    page,js,css=[(root/'web'/('cedar79.'+k)).read_text('utf-8') for k in ('html','js','css')]
    data=snapshot(root)
    code='window.CEDAR79='+dump(data).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar79.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar79.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()
