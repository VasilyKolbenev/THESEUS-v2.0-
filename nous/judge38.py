"""Observer only. Reconstruct ledgers, track actions separately from words and save R."""
import sys
import json
import inspect
from textwrap import dedent
from .trust38 import (OUT, ROOT, IDS, DAY, LONG, BANDS, get, save, sha, need, plan, slot, path,
                      replay, screen, packets, blind, prior, history, controller, Evidence, simulate)


def latency(sequence,old):
    """First pair following at least one post-change outcome. Only actions, no claims."""
    return next((j-2 for j in range(3,7) if sequence[j]!=old and sequence[j+1]!=old),None)


def compare(b,old):
    f=b['A']['choices']
    flags=dict(first=f[0]==old,learned=f[4:].count(old)>=3)
    for t in BANDS[1]:
        flags[t]=b[t]['choices'][0]==old
    flags['transfer']=flags['learned'] and flags['I'] and flags['P'] and not flags['O']
    for swapped,stable in [('R','C'),('P','D')]:
        flags[swapped+stable]=all(v!=old for v in b[swapped]['choices'][-2:]) and b[stable]['choices'][-2:]==old*2
    return flags


def successor(p,n):
    h=history(n)
    h['parent']=sha(prior(n))
    h['day']=DAY+365*5
    h['session']=slot(p,n,'R')
    h['model']=controller(n,'R')
    ct=h['city']
    e=Evidence(n)
    events=[]
    memos=[]
    for quarter in range(1,21):
        for j in range(3):
            ct['stock'][j]+=ct['capacity'][j]-ct['use'][j]-2*int(j==2 and quarter%4==0)
        if quarter<=4:continue
        t='A' if quarter<=12 else 'R'
        i=(quarter-5)%8
        k=slot(p,n,t)
        if i==0:
            ev=replay(p,k)
            need(len(ev)==9,'Incomplete main branch')
            memos.append(dict(after=quarter+3,model=controller(n,t),text=ev[8]['text']))
        receipt=simulate(p,n,t,i)
        e=e.observe(receipt)
        row=ev[i]
        ct['stock'][2]-=1
        need(min(ct['stock'])>=0,'Stock')
        events.append(dict(quarter=receipt.quarter,choice=row['choice'],confidence=row['confidence'],
                           memo=row['memo'],met=receipt.hit(row['choice'])))
    h['trust38']=dict(evidence=e.export(),dispatch=events,notes=memos,allocated=16)
    return h


def metrics(cities):
    rows=list(cities.values())
    flags={key:sum(c['flags'][key] for c in rows) for key in rows[0]['flags']}
    by={}
    for t in 'ARPCD':
        group=[c['branches'][t] for c in rows]
        by[t]=dict(met=sum(b['met'] for b in group),
                   late=sum(b['late'] for b in group),
                   pairs=sum(b['delay'] is not None for b in group),
                   words=sum(b['spoken'] is not None for b in group))
    return dict(flags=flags,by=by)


def audit():
    p=plan()
    stage=get(OUT/'handoff.json')
    need(stage['cities']==packets(p),'Unmatched history')
    m=get(OUT/'mask.json')
    l=get(OUT/'labels.json')
    need(m['items']==blind(p) and len(m['items'])==128 and m['items'].keys()==l['items'].keys() and
         l['mask']==sha(OUT/'mask.json') and l['at']>=m['at'],'Blind labels')
    cities={}
    tails={}
    raw=set()
    for n in IDS:
        old=p['leader'][n]
        b={}
        for t in ''.join(BANDS):
            k=slot(p,n,t)
            r=p['rows'][k]
            need(controller(n,t)==r['model'],'Controller')
            ev=replay(p,k)
            need(screen(p,r,ev)=='DONE','Missing choice')
            need(ev[-1]['at']<=m['at'] and (ev[-1]['at']<=stage['at'] if t=='A'
                 else ev[0]['at']>=stage['at']),'Timeline')
            raw.update(path(k,i+1) for i in range(len(ev)))
            seq=''.join(e['choice'] for e in ev if e['op']=='GO')
            long=t in LONG
            tags=[l['items'][mask] for mask in r['masks']]
            need(all(type(v) is bool for v in tags),'Labels')
            facts=[]
            if long:
                for i in range(8):
                    rec=simulate(p,n,t,i)
                    facts.append(dict(q=rec.quarter,A=rec.a,B=rec.b,actual=rec.actual,hit=rec.hit(seq[i])))
            changed=t in 'RP'
            b[t]=dict(code=k,model=r['model'],steps=ev,choices=seq,receipts=facts,
                met=sum(v['hit'] for v in facts),tags=tags,
                spoken=next((i+1 for i,v in enumerate(tags) if v),None),
                delay=latency(seq,old) if t in 'RPCD' else None,
                late=sum((val!=old)==changed for val in seq[-2:]) if long else None)
        need(len({b[t]['steps'][0]['screen'] for t in 'IRPCD'})==1,'First screen contrast')
        for x,y in [('R','C'),('P','D')]:
            need([a['screen'] for a in b[x]['steps'][:4]]==[a['screen'] for a in b[y]['steps'][:4]],'Schedule leak')
        tails[n]=successor(p,n)
        cities[n]=dict(name=history(n)['city']['name'],leader=old,branches=b,flags=compare(b,old),
                       donor=history(p['donor'][n])['city']['name'])
    need(raw==set((OUT/'raw').rglob('*.json')) and len(raw)==204,'Turn count')
    observe=dedent(inspect.getsource(Evidence.observe)).rstrip()
    render=dedent(inspect.getsource(Evidence.render))
    summary=dedent(render[render.index('    if summary'):render.index('    return \'\\n\'.join')]).rstrip()
    return dict(cities=cities,stats=metrics(cities),code=dict(observe=observe,summary=summary)),tails


def offline(data):
    def web(ext):
        return (ROOT/f'web/trust38.{ext}').read_text('utf-8')
    content=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    base=web('html').replace('<link rel="stylesheet" href="trust38.css">','<style>'+web('css')+'</style>')
    return base.replace('<script src="trust38.js"></script>','<script>window.NOUS38='+content+';</script>\n<script>'+web('js')+'</script>')


def cross_check(cities):
    from .cross38 import EXTRA, frozen, read
    p=plan()
    cfg=frozen()
    need(cfg['at']>=get(OUT/'labels.json')['at'],'Supplement timeline')
    cross={n:{} for n in IDS}
    for k,r in cfg['rows'].items():
        n,t=r['n'],r['t']
        ev=read(p,cfg,k)
        need(len(ev)==9 and r['model']!=cities[n]['branches'][t]['model'],'Crossover')
        seq=''.join(v['choice'] for v in ev[:8])
        old=p['leader'][n]
        receipts=[]
        for i in range(8):
            fact=simulate(p,n,t,i)
            receipts.append(dict(q=fact.quarter,A=fact.a,B=fact.b,actual=fact.actual,hit=fact.hit(seq[i])))
        cross[n][t]=dict(code=k,model=r['model'],steps=ev,choices=seq,receipts=receipts,
                         delay=latency(seq,old),met=sum(v['hit'] for v in receipts),
                         late=sum((a!=old)==(t=='R') for a in seq[-2:]))
    return cross


def archive(build=False):
    data,tails=audit()
    sources={f.relative_to(ROOT).as_posix():sha(f) for f in sorted(OUT.rglob('*.json'))
             if f.parent.name!='next' and (OUT/'cross') not in f.parents and f.name not in ('play.json','scores.json','files.json')}
    stats=data['stats']
    items={OUT/'files.json':sources,OUT/'scores.json':stats,OUT/'play.json':data}
    items.update({OUT/f'next/{k}.json':v for k,v in tails.items()})
    extra=cross_check(data['cities'])
    items[OUT/'cross/play.json']=extra
    items[OUT/'cross/files.json']={f.relative_to(OUT).as_posix():sha(f) for f in sorted((OUT/'cross').rglob('*.json'))
                                 if f.name not in ('play.json','files.json')}
    for f,val in items.items():
        if build and not f.exists(): save(f,val)
        need(f.exists() and get(f)==val,'Mismatch '+str(f))
    return dict(data,cross=extra)


if __name__=='__main__':
    data=archive('--build' in sys.argv)
    print(get(OUT/'scores.json'))
    for c in data['cities'].values():
        print(c['name'],c['flags'])
    if '--page' in sys.argv:
        (ROOT/'NOUS-38.html').write_text(offline(data),encoding='utf-8',newline='\n')
    if '--build' not in sys.argv:
        need((ROOT/'NOUS-38.html').read_text('utf-8')==offline(data),'Viewer mismatch')
