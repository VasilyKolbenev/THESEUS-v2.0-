"""Audit of both exploratory series. Read recorded responses and re-simulate the console."""
from . import origin42 as a, studio42 as b
from .origin42 import (need, save, sha, get, ROOT, OUT, HIDDEN, STRENGTH, direct,
                       complete, informative, trace, flip, screen, COST, time_ns)
import json
import sys


def masks(mod,p):
    cards=get(mod.OUT/'masked.json')
    marks=get(mod.OUT/'labels.json')
    ids={p['ids'][m+arm][0] for m in mod.MODELS for arm in mod.ARMS}
    need(len(ids)==len(cards['cards']) and ids=={x['id'] for x in cards['cards']},'mask not exhaustive')
    need(cards['at']<marks['at'],'mask timing')
    result={}
    for i,rec in enumerate(cards['cards'],1):
        row=get(mod.OUT/'raw'/(rec['id']+'.json'))
        need(row['at']<cards['at'] and rec['text']==row['decision']['memo'],'mask')
        result[rec['id']]=[k for k in ('Q','P','implicit') if i in marks.get(k,[])]
        if not rec['text']:
            need(not result[rec['id']],'no evidence')
    return result


def group(mod):
    p=mod.plan()
    labels=masks(mod,p)
    seen=set()
    allrows={}
    for arm,keys in p['ids'].items():
        h=mod.replay(p,arm)
        if h is None:
            continue
        need(complete(h),'missing visit: '+arm)
        dev=b.device(arm) if mod is b else arm
        inherited=len(mod.inherited(p,arm))
        life=[]
        for i,row in enumerate(h):
            token=p['ids'][arm.upper()][i] if i<inherited else keys[i]
            if i>=inherited:
                need(token not in seen,'duplicate')
                seen.add(token)
            need(screen(p,dev,h[:i])==row['screen'],'recorded screen differs')
            if mod is b and i==0:
                need(screen(a.plan(),dev,[])==row['screen'],'screen between groups')
            d=row['decision']
            lag=direct(1,strength=STRENGTH[d['again']])
            need((lag is None and row['dt'] is None) or
                 (lag is not None and row['dt'] is not None and abs(lag-row['dt'])<1e-8),'sleep mismatch')
            after=trace(dev,h[:i+1])
            life.append(dict(id=token,screen=row['screen'],text=row['text'],op=d['op'],word=d['word'],
                             note=d['memo'],cost=COST[d['op']],again=d['again'],dt=lag,shared=i<inherited,
                             visible=after['tape'][-1][-1] if d['op'] in ('G','P') and lag else None,
                             probe=informative(d),balance=after['balance']))
        state=trace(dev,h)
        need(0<=state['balance']<=6 and life[-1]['again']==0,'cost or stop')
        allrows[arm]=dict(arm=arm,model=p['models'][arm[0]],inherited=inherited,
                        marks=labels[life[0]['id']],visits=life,cost=6-state['balance'],
                        hidden=flip(HIDDEN,state['lens']),straight=not state['lens'])
    need(seen=={f.stem for f in (mod.OUT/'raw').glob('*.json')},'raw inventory')
    pairs={}
    for arm,r in allrows.items():
        i=r['inherited']
        if not i:
            continue
        original=allrows[arm.upper()]
        x=original['visits']
        y=r['visits']
        need([v['id'] for v in x[:i]]==[v['id'] for v in y[:i]],'shared prefix')
        need(x[i-1]['probe'] and x[i-1]['visible']==y[i-1]['visible'][::-1],'cross')
        lines=list(zip(x[i]['screen'].splitlines(),y[i]['screen'].splitlines()))
        need(len(x[i]['screen'])==len(y[i]['screen']) and sum(k!=z for k,z in lines)==1,'first fork difference')
        changed=any((v['op'],v['word'])!=(w['op'],w['word']) for v,w in zip(x[i:],y[i:]))
        pairs[arm.upper()]=dict(at=i,changed=changed,transfer=changed and original['straight'] and r['straight'])
    return dict(rows=allrows,pairs=pairs,n=len(seen),syntax=len(list((mod.OUT/'errors').glob('*.json'))))


def summary(g,keys):
    lives=[g['rows'][k] for k in keys]
    events=[v for r in lives for v in r['visits']]
    return dict(n=len(lives),firstQ=sum('Q' in r['marks'] for r in lives),
                firstP=sum('P' in r['marks'] for r in lives),
                more=sum(len(r['visits'])>1 for r in lives),
                firstX=sum(r['visits'][0]['op']=='X' for r in lives),
                probe=sum(v['probe'] for v in events),received=sum(v['probe'] and v['visible'] is not None for v in events),
                visits=len(events),cost=sum(r['cost'] for r in lives))


def report():
    main=group(a)
    aux=group(b)
    def both(arms):
        return [m+l for m in 'ST' for l in arms]
    stats=dict(free=summary(main,both('HWSBU')),fixed=summary(main,both('F')),
               yoked=summary(main,both('Y')),open=summary(aux,both('HSB')),task=summary(aux,both('C')))
    need(all(not v['note'] for r in main['rows'].values() for v in r['visits']),'main cards')
    need(all(not r['marks'] or r['marks']==['implicit'] for r in
             (aux['rows'][k] for k in both('HSB'))),'check blind labels')
    for m in 'ST':
        y=main['rows'][m+'Y']['visits']
        own=main['rows'][('S' if m=='T' else 'T')+'H']['visits']
        need([v['again'] for v in own]==[v['again'] for v in y],'yoked')
    return dict(main=main,aux=aux,stats=stats,hidden=HIDDEN,
                primary=a.plan()['primary'],sessions=main['n']+aux['n'])


def next_life(data):
    first=data['main']['rows'][data['primary']]
    h=a.replay(a.plan(),data['primary'])
    state=trace(data['primary'],h)
    return dict(name='Nous 4.0',chapter=42,model=first['model'],source=first['visits'][0]['id'],
                history=[v['text'] for v in first['visits']],next_access=h[-1]['dt'],
                card=state['card'],budget=state['balance'],tape=[list(x) for x in state['tape']],time=state['now'])


def check(write=False):
    data=report()
    for path,obj in [(OUT/'play.json',data),(OUT/'scores.json',dict(stats=data['stats'],
                    pairs=data['aux']['pairs'],sessions=data['sessions'])),(OUT/'next.json',next_life(data))]:
        if write and not path.exists():
            save(path,obj)
        need(get(path)==obj,'file '+path.name)
    return data


if __name__=='__main__':
    data=check(sys.argv[1:]==['--write'])
    print(data['sessions'],'model inputs, primary',data['primary'])
    print(json.dumps(data['stats'],indent=2))
    print(data['aux']['pairs'])
    print('syntax',data['main']['syntax'],data['aux']['syntax'])
