"""Audit every scene and project only the designated four actions into their cities."""
from .council34 import ex, BASE, DIR, ROUNDS, layout, path, plan, replay
from time import time_ns
from copy import deepcopy
import json
import sys


def annotate(yes):
    mask=ex.read(DIR/'mask.json')
    ex.check(set(yes)<=set(mask['rows']) and len(yes)==len(set(yes)), 'Mask labels')
    ex.save(DIR/'labels.json',dict(at=time_ns(), mask=ex.digest(DIR/'mask.json'),
                                    values={k:k in yes for k in mask['rows']}))


def evaluate(row,steps):
    checks,order=layout(row)
    paid=checks['AB'.index(steps[1]['op'])]
    choice=order['ABCD'.index(steps[2]['op'])]
    return ex.outcome(row['t'][0],paid,choice)


def successor(n,code,row,steps):
    ex.check(row['t']==ex.CANON[n] and row['n']==n, 'Forbidden branch')
    state=deepcopy(ex.history(n))
    action=evaluate(row,steps)
    c=state['city']
    c['stock'][2]-=action['spent']+action['small']
    for i in range(4):
        for j in range(3):
            c['stock'][j]+=c['capacity'][j]-c['use'][j]-2*int(i==3 and j==2)
        ex.check(min(c['stock'])>=0,'Credit')
    state.update(parent=ex.digest(ex.prior(n)),day=state['day']+365,session=code)
    update=ex.after(n,row['t'],action['paid'])
    state['revise34']=dict(source=ex.street(n,row['t']).split('\n№01 · ')[-1],
                          inspection=update if action['paid'] else None, projectCost=10,
                          inspectionCost=int(action['paid']), smallRequests=action['small'],
                          choice=ex.investments(n,[action['action']]).split('\n')[-1][3:],
                          demand=ex.PROJECTS[n][0],status='funded')
    return state


def audit():
    p=plan()
    mask=ex.read(DIR/'mask.json')
    labels=ex.read(DIR/'labels.json')
    ex.check(labels['mask']==ex.digest(DIR/'mask.json') and labels['at']>=mask['at'],'Labels')
    ex.check(len(mask['rows'])==40 and set(mask['rows'])==set(labels['values']),'Rows')
    histories={}
    rows={n:{} for n in ex.IDS}
    for code,r in p['rows'].items():
        n,t=r['n'],r['t']
        steps=replay(p,code)
        ex.check(len(steps)==3 and steps[-1]['at']<=mask['at'],'Completeness')
        ex.check(mask['rows'][r['mask']]==steps[0]['text'],'Disposition')
        mark=labels['values'][r['mask']]
        ex.check(type(mark)==bool and r['model']==ex.history(n)['model'],'Actor')
        res=evaluate(r,steps)
        desc=ex.investments(n,[res['action']]).split('\n')[-1][3:]
        rows[n][t]=dict(code=code,free=steps[0]['text'],request=mark,steps=steps,desc=desc,**res)
        if t==ex.CANON[n]:
            histories[n]=successor(n,code,r,steps)
    stats=ex.aggregate(rows)
    stats['spontaneous']={t:sum(rows[n][t]['request'] for n in ex.IDS) for t in ROUNDS}
    pairs=[(rows[n][t],rows[n][t+'2']) for n in ex.IDS for t in 'RT']
    stats['repeat']=dict(right=sum(y['correct'] for x,y in pairs),paid=sum(y['paid'] for x,y in pairs),
        same=sum(x['action']==y['action'] for x,y in pairs),sameCheck=sum(x['paid']==y['paid'] for x,y in pairs))
    cities={n:dict(name=ex.history(n)['city']['name'],model=ex.history(n)['model'],main=ex.CANON[n],
                   goal=ex.history(n)['will33']['priority'],project=ex.history(n)['will33']['allocation'],
                   cases=rows[n]) for n in ex.IDS}
    return dict(cities=cities,stats=stats,names=ex.ACTIONS),histories

def archive(build=False):
    data,states=audit()
    items={DIR/'scores.json':data['stats'],DIR/'play.json':data}
    items.update({DIR/f'next/{k}.json':v for k,v in states.items()})
    for f,d in items.items():
        if build and not f.exists():
            ex.save(f,d)
        ex.check(ex.read(f)==d,'Replay '+str(f))
    return data


if __name__=='__main__':
    if '--labels' in sys.argv:
        annotate(sys.argv[2:])
    else:
        d=archive('--build' in sys.argv)
        print(d['stats'])
        for n,r in d['cities'].items():
            print(r['name'],r['main'], ' '.join(t+'='+a['action']+('*' if a['paid'] else '')+('!' if a['request'] else '') for t,a in r['cases'].items()))
