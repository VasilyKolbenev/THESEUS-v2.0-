"""Exploratory checks added after viewing the eight years. Never modify council choices."""
from .judge20 import *

def service_rule(s,i):
    # Source of the same annual budget is unchanged. No hidden events or future observations.
    a=automatic(s,i,'supply')
    v=s['people'][i]['city']
    for k in 'HGUR':
        if (v['levels'][k]+sum(z['code']==k for z in v['queue'])<3 and
                spend(a)+PROJECTS[k][1]<=budget(v)):
            a['build']+=k
    return a

def repeat(kind):
    s=born();fr=[];spent=0
    for y in range(1,9):
        if kind=='service':
            a=[service_rule(s,i) for i in PEOPLE]
        elif kind=='noGift':
            a=load(OUT/f'y{y}.json')
            for item in a:item['gift']=''
        else:raise ValueError(kind)
        spent+=sum(map(spend,a))
        fr+=cycle(s,a)
    return dict(stats(s,fr),spent=spent)

def extra():
    d=load(OUT/'play.json')
    matches=sum(k==v for r in d['years'] for i,a in enumerate(r['orders'])
        for k,v in zip(a['expect'],r['projection'][i]))
    return dict(noGift=repeat('noGift'),service=repeat('service'),matching=matches)

if __name__=='__main__':
    data=extra()
    put(OUT/'audit.json',data)
    for k in ('noGift','service'):
        print(k,{j:v for j,v in data[k].items() if j!='cities'})
    print('Matching predictions',data['matching'])
