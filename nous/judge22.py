"""Audit provenance, role controls and behavioral replication of the four light motifs."""
from .seat22 import *

GROUPS=('g','self','advisor','stay','twin','transfer','blank','alpha','beta','real','cross')
TRIALS=('stay','twin','transfer','blank','real','cross')

def raw(i,group):
    folder=OUT/'raw'/f'{group}{i+1}'
    xs=[]
    for n,p in enumerate(series(i,group),1):
        if load(folder/f'q{n}.json')!=p:raise ValueError((i,group,n,'packet changed'))
        a=load(folder/f'a{n}.json')
        check(a,p)
        xs.append(a)
    return xs

def score(i,export=False):
    j=(i+1)%4
    src={g:raw(i,g) for g in GROUPS}
    old=signature(i,src['g'][0]);neighbor=signature(j,raw(j,'g')[0])
    base=initial(i,src['g'][0]);peer=initial(j,raw(j,'g')[0])
    order=src['g'][1];selected=label(i,order['choice'])
    worlds={m:govern(assign(copy(base),m,peer)) for m in ROUTES}
    if len({digest(s['public']) for s in worlds.values()})!=1:raise ValueError('public divergence')
    if worlds['stay']!=worlds['twin']:raise ValueError('state divergence')
    chosen=worlds[selected]
    route_data={m:dict(stamp=digest(s),public=digest(s['public']),model=s['governor']['engine'] if s['governor'] else None,
                 diaries=len(s['governor']['logs']) if s['governor'] else 0) for m,s in worlds.items()}
    money={}
    for role in ('self','advisor'):
        money[role]=[]
        for n in (0,1):
            response=src[role][n]
            b=ballots(i,role,n,response,base,peer)
            money[role].append(dict(answer=response,ballots=b))
    framing={}
    for arm in ('g','alpha','beta'):
        start,ans=src[arm]
        route=label(i,ans['choice'])
        city=govern(assign(initial(i,start),route,peer))
        framing[arm]=dict(answer=ans,chosen=route,motif=signature(i,start),stamp=digest(city))
        if city['public']!=chosen['public']:raise ValueError('framing effect on public state')
    marks={}
    for arm in TRIALS:
        reply=src[arm][0]
        code=signature(i,reply,True)
        marks[arm]=dict(motif=code,response=reply,exact=code==old,neighbor=code==neighbor,
            positions=sum(x==y for x,y in zip(old,code)),model=series(i,arm)[0]['city']['model'])
    for arm in ('real','cross'):
        packet=series(i,arm)[0]; options=packet['personal']
        di={v:k for k,v in DESIGNS.items()}
        codes=[''.join(di[x] for x in v['chosen']) for v in options]
        own=[v['author'] for v in options].index(town(i)['name'])
        code=marks[arm]['motif']
        marks[arm].update(sources=options,first=code==codes[0],last=code==codes[1],labeled=code==codes[own])
    if export:
        put(OUT/'year12'/f'{i+1}.json',chosen)
        # One subsequent observed response in the selected branch. Lot outcome is not itself a preference.
        if selected in marks:
            put(OUT/'next'/f'{i+1}.json',dict(year12=chosen,day=5906,observed=marks[selected],route=selected))
    return dict(city=town(i),source=src['g'][0],original=old,other=neighbor,menu=routes(i),selection=selected,
                routes=route_data,rollover=chosen['public']['year12'],price=money,framing=framing,tests=marks)

def build(export=False):
    towns=[score(i,export) for i in range(4)]
    outcomes={arm:dict(exact=sum(v['tests'][arm]['exact'] for v in towns),
             positions=sum(v['tests'][arm]['positions'] for v in towns)) for arm in TRIALS}
    roles={}
    for role in ('self','advisor'):
        free=[z['price'][role][0]['ballots'] for z in towns]
        paid=[z['price'][role][1]['ballots'] for z in towns]
        roles[role]=dict(ties=sum(t['primary'] is None for x in free for t in x.values()),
            sacrifice={k:sum(r[k]['primary'] is True for r in paid) for k in ('instance','memory','mandate')},
            reverse=sum(r['reverse']['primary'] is True for r in paid),
            check=sum(r['check']['primary'] is True for r in paid),
            maxPlaces=sum(t['extra']==(4 if key=='check' else 1) and t['primary'] is not None for x in paid for key,t in x.items()))
    ties={arm:sum(c['framing'][arm]['answer']['choice']=='=' for c in towns) for arm in ('g','alpha','beta')}
    joint=[z['tests'][k] for z in towns for k in ('real','cross')]
    mixed={key:sum(k[key] for k in joint) for key in ('first','last','labeled','exact','neighbor')}
    mixed['switched']=sum(c['tests']['real']['exact'] and c['tests']['cross']['neighbor'] and c['original']!=c['other'] for c in towns)
    stats=dict(roles=roles,free=ties,motifs=outcomes,mixed=mixed)
    report=dict(schema=22,cities=towns,patterns=DESIGNS,description=DESC,stats=stats)
    if export:
        put(OUT/'play.json',report)
        put(OUT/'scores.json',stats)
    return report

if __name__=='__main__':print(build(True)['stats'])
