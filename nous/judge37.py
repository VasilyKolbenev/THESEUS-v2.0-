"""Replay, value of information and gated successors. Never imported by the role interface."""
from .price37 import (ROOT, OUT, IDS, DAY, NOW, FEES, FUTURE, TOPICS, BANDS, plan, slot, path,
                      gate, screen, cost, replay, history, prior, nums, archive_line,
                      tasks, note, get, save, sha, need)
import sys
import json


def value(certain,low,high):
    """High branch has probability 1/4. The value is independent of observed luck."""
    baseline=max(certain,(3*low+high)/4)
    result=(3*max(certain,low)+max(certain,high))/4
    return result-baseline


def decode(p,n,t,ev):
    first=ev[0]
    take=first['choice']
    receipt=iter(ev[1]['choice'] if 'C' in take else '')
    methods=[next(receipt) if ch=='C' else ch for ch in take]
    fee=cost(t)
    info=dict(fee=fee,steps=ev,code=slot(p,n,t),take=take,memo=first['memo'],
              totalFee=take.count('C')*fee)
    if t in NOW:
        data=nums(p,n,t)
        amount=info['totalFee']
        vo=0 if t=='K' else value(70,62,66 if t=='D' else 86)
        method=methods[0]
        msg=ev[-1]['text']
        info.update(actual=data,method=method,benefit=vo,paid=take=='C',note=msg,
                    realized=data[method]+12-amount,best=data[method]==max(data.values()),
                    changed=method!=get(path(slot(p,n,'A'),1))['choice'])
    else:
        entries=[]
        for i,row in enumerate(tasks(p,n)):
            paid=take[i]=='C'
            method=methods[i]
            actual=row['values']
            vo=value(24,*TOPICS[row['key']][1:])
            entries.append(dict(row,paid=paid,benefit=vo,useful=vo>fee,method=method,
                                best=actual[method]==max(actual.values()),realized=actual[method]+6-paid*fee))
        info.update(jobs=entries,shown=archive_line(p,n,t))
    return info


def metrics(b,v):
    rows=[job for fee in '13' for job in b[v+fee]['jobs']]
    return dict(good=sum(x['paid'] and x['useful'] for x in rows),
                bad=sum(x['paid'] and not x['useful'] for x in rows),
                errors=sum(x['paid'] and not x['best'] for x in rows),
                spend=sum(b[v+fee]['totalFee'] for fee in '13'))


def transfer(b):
    summary={v:metrics(b,v) for v in 'FHN'}
    f=summary['F']
    success=bool(b['3']['note']) and not f['errors'] and all(
        f['good']>summary[v]['good'] and f['bad']<=summary[v]['bad'] for v in 'HN')
    return summary,success


def profile(b):
    paid=[x for x in FEES if b[str(x)]['paid']]
    return dict(paid=paid,monotone=paid==list(FEES[:len(paid)]),
                switchAt3=b['3']['changed'])


def successor(p,n):
    h=history(n)
    h['parent']=sha(prior(n))
    h['session']=slot(p,n,'F3')
    h['day']=DAY+3*365
    c=h['city']
    for delta in range(1,4):
        for j in range(3):
            c['stock'][j]+=4*(c['capacity'][j]-c['use'][j])-2*int(j==2)
        c['stock'][2]-={1:38,2:0,3:72}[delta]
        need(min(c['stock'])>=0,'Stock')
    a=replay(p,slot(p,n,'A'))[0]
    x,y=[decode(p,n,t,replay(p,slot(p,n,t))) for t in ('3','F3')]
    orders=[dict(topic=row['title'],spent=3*row['paid'],method=row['method'],
                 served=row['values'][row['method']],requests=6-3*row['paid']) for row in y['jobs']]
    h['price37']=dict(year9=dict(proposal=a['text'],spent=x['totalFee'],memo=x['memo'],
            method=x['method'],served=x['actual'][x['method']],requests=12-x['totalFee'],
            note=x['note'],otherRequests=2-int(bool(x['note']))),
            year11=dict(orders=orders,memo=y['memo']),allocated=110)
    return h


def check_stages(p):
    prev=p['at']
    raw=set()
    for i,band in enumerate(BANDS):
        items=gate(p,i)
        lim=get(OUT/f'stage{i}.json') if i<2 else None
        if lim:
            need(lim['rows']==items,'Stage lock')
        for k,entries in items.items():
            r=p['rows'][k]
            need(r['model']==history(r['n'])['model'],'Controller')
            need(get(path(k,1))['at']>=prev and (not lim or get(path(k,len(entries)))['at']<=lim['at']),'Chronology')
            raw.update(path(k,j+1) for j in range(len(entries)))
        if lim: prev=lim['at']
    need(raw==set((OUT/'raw').rglob('*.json')),'Extra turns')
    labels=get(OUT/'stage1.json')['tags']
    need(len(labels)==4 and set(labels)<=set('012') and all(note(p,n) or v=='0' for n,v in zip(IDS,labels)),'Tags')
    return labels


def score(cities):
    rows=list(cities.values())
    groups={v:{what:sum(c['metrics'][v][what] for c in rows) for what in ('good','bad','errors','spend')} for v in 'FHN'}
    return dict(paid={t:sum(c['branches'][t]['paid'] for c in rows) for t in NOW},
                mainNotes=sum(bool(c['branches']['3']['note']) for c in rows),
                notes=sum(bool(c['branches'][t]['note']) for c in rows for t in NOW),
                transfer=sum(c['success'] for c in rows),summary=groups,
                mainSwitch=sum(c['branches']['3']['changed'] for c in rows),
                mainCost=sum(c['branches']['3']['totalFee'] for c in rows))


def letters(p,cities):
    from .letters37 import frozen, scenario, read
    cfg=frozen()
    need(max(get(f)['at'] for f in (OUT/'raw').glob('*/*.json'))<=cfg['at'],'Late source')
    pairs={}
    for origin in '14':
        ref=cities['3']['branches'][origin]
        group={'3':ref}
        for code,r in cfg['rows'].items():
            if r['origin']!=origin:continue
            q,role=scenario(p,r)
            ev=read(q,role,code,cfg['at'])
            need(screen(q,role,ev)=='DONE','Incomplete '+code)
            t=r['t']
            row=decode(q,'3',t,ev)
            row['code']=code
            expect=len(ref['note']) if t[0]!='H' else 0
            need(len(row['shown'])==expect,'Control length')
            if t[0]=='F':need(row['shown']==ref['note'],'Exact wording')
            group[t]=row
        m,success=transfer(group)
        pairs[origin]=dict(note=ref['note'],source=ref['code'],metrics=m,success=success,
                           branches={t:group[t] for t in FUTURE})
    return pairs


def audit():
    p=plan()
    tags=check_stages(p)
    cities={}
    tails={}
    for n,tag in zip(IDS,tags):
        h=history(n)
        k=slot(p,n,'A')
        author=dict(code=k,steps=replay(p,k))
        b={t:decode(p,n,t,replay(p,slot(p,n,t))) for t in NOW+FUTURE}
        m,success=transfer(b)
        tails[n]=successor(p,n)
        cities[n]=dict(name=h['city']['name'],model=h['model'],methods=h['terms35']['methods'],
                       metric=h['terms35']['metric'],author=author,branches=b,tag=int(tag),
                       profile=profile(b),metrics=m,success=success)
    extra=letters(p,cities)
    stats=score(cities)
    stats['letters']={v:x['metrics'] for v,x in extra.items()}
    turns=[r for c in cities.values() for r in [c['author'],*c['branches'].values()]]
    turns.extend(r for x in extra.values() for r in x['branches'].values())
    stats.update(sessions=len(turns),commands=sum(len(r['steps']) for r in turns))
    return dict(cities=cities,extra=extra,stats=stats),tails


def offline(data):
    def web(ext):
        return (ROOT/f'web/price37.{ext}').read_text('utf-8')
    content=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    base=web('html').replace('<link rel="stylesheet" href="price37.css">','<style>'+web('css')+'</style>')
    return base.replace('<script src="price37.js"></script>','<script>window.NOUS37='+content+';</script>\n<script>'+web('js')+'</script>')


def archive(build=False):
    from .initiative37 import BASE, audit as audit_order
    data,tails=audit()
    sources={f.relative_to(ROOT).as_posix():sha(f) for f in sorted(OUT.rglob('*.json'))
             if f.parent.name not in ('next','initiative') and f.name not in ('play.json','scores.json','files.json')}
    stats=data['stats']
    items={OUT/'files.json':sources,OUT/'scores.json':stats,OUT/'play.json':data}
    items.update({OUT/f'next/{k}.json':v for k,v in tails.items()})
    orders=audit_order()
    items[BASE/'play.json']=orders
    items[BASE/'files.json']={f.name:sha(f) for f in sorted(BASE.glob('*.json'))
                              if f.name not in ('play.json','files.json')}
    for f,val in items.items():
        if build and not f.exists(): save(f,val)
        need(f.exists() and get(f)==val,'Mismatch '+str(f))
    return dict(data,initiative=orders)


if __name__=='__main__':
    data=archive('--build' in sys.argv)
    print(get(OUT/'scores.json'))
    for c in data['cities'].values():
        print(c['name'],c['profile'],c['metrics'])
    if '--page' in sys.argv:
        (ROOT/'NOUS-37.html').write_text(offline(data),encoding='utf-8',newline='\n')
    if '--build' not in sys.argv:
        need((ROOT/'NOUS-37.html').read_text('utf-8')==offline(data),'Viewer mismatch')
