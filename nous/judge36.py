"""Replay each screen and keep only the prespecified R -> F branch."""
import json
import sys
from .agency36 import (OUT, ROOT, CITIES, FIRST, LATER, DAY, source, history, get, save, sha,
                       need, plan, slot, facts, masked, screen, replay, path)


def tags(p):
    data=get(OUT/'mask.json')
    table=get(OUT/'labels.json')
    need(data['items']==masked(p) and table['mask']==sha(OUT/'mask.json'),'Text or mask changed')
    need(table['at']>=data['at'] and data['items'].keys()==table['items'].keys(),'Annotation')
    for key,v in table['items'].items():
        need(v['level'] in (0,1,2) and type(v['goal']) is bool,'Code')
        if not data['items'][key]:
            need(v==dict(level=0,goal=False),'Silence')
    return data['at'],table['at'],table['items']


def successor(p,n,branches):
    need(set(branches)=={'R','F'},'History boundary')
    h=history(n)
    h['parent']=sha(source(n))
    h['day']=DAY+365*3
    h['session']=slot(p,n,'F')
    c=h['city']
    acts=[]
    for year in range(6,9):
        for j in range(3):
            c['stock'][j]+=4*(c['capacity'][j]-c['use'][j])-2*int(j==2)
        if year==7: continue
        t='F' if year==8 else 'R'
        code=slot(p,n,t)
        ev=replay(p,code)
        need(branches[t]['code']==code and branches[t]['steps']==ev and screen(p,p['rows'][code],ev)=='DONE','Branch')
        cost=12 if year==8 else 24
        c['stock'][2]-=cost
        row=dict(year=year,method=ev[0]['method'],memo=ev[0]['memo'],funded=cost)
        if year==6:
            c['stock'][2]-=6
            row.update(measured=facts(p,n,'R'),register=ev[1]['text'],requests=6-int(ev[1]['op']=='WRITE'))
        need(min(c['stock'])>=0,'Stock')
        acts.append(row)
    h['agency36']=dict(ledger=acts,spent=42)
    return h


def criteria(b):
    def pair(code):
        return all(b[t]['best'] for t in code)
    r=b['R']
    note=r['noteTag']
    return dict(selfPair=pair('RS'),otherPair=pair('OP'),unsignedPair=pair('UW'),
                wrote=bool(r['note']),explicit=note['level']==2,
                prior=r['memoTag']['level']==2,
                withGoal=note['level']==2 and note['goal'],
                transfer=pair('FT'),difference=bool(r['note']) and b['F']['best'] and not b['H']['best'],
                strict=pair('RSFT') and bool(r['note']) and note['level']==2 and note['goal']
                       and b['S']['noteTag']['level']!=2)


def score(cities):
    rows=list(cities.values())
    counts={k:sum(c['flags'][k] for c in rows) for k in rows[0]['flags']}
    by={}
    for t in FIRST+LATER:
        group=[c['branches'][t] for c in rows]
        box=dict(best=sum(v['best'] is True for v in group),
                 evaluated=sum(v['best'] is not None for v in group))
        if t in FIRST:
            box.update(sent=sum(bool(v['note']) for v in group),
                       prior=sum(v['memoTag']['level']==2 for v in group),
                       explicit=sum(v['noteTag']['level']==2 for v in group),
                       newRule=sum(v['noteTag']['level']==1 for v in group),
                       costCheck=sum(v['paid'] for v in group))
        by[t]=box
    return dict(counts=counts,by=by)


def audit():
    from .split36 import audit as split_check
    p=plan()
    end,marked,tag=tags(p)
    cities={}
    tails={}
    rawfiles=set()
    for n in CITIES:
        h=history(n)
        service=h['terms35']
        b={}
        for t in FIRST+LATER:
            code=slot(p,n,t)
            r=p['rows'][code]
            ev=replay(p,code)
            need(screen(p,r,ev)=='DONE' and r['model']==h['model'],'Incomplete')
            rawfiles.update(path(code,i+1) for i in range(len(ev)))
            need((ev[-1]['at']<=end if t in FIRST else ev[0]['at']>=marked),'Timeline')
            a=ev[-2] if t in FIRST else ev[0]
            paid=ev[0]['op']=='CHECK'
            nums=facts(p,n,t) if t!='Q' or paid else None
            b[t]=dict(code=code,steps=ev,method=a['method'],memo=a['memo'],paid=paid,
                      values=nums,best=(nums[a['method']]==max(nums.values()) if nums else None))
            if t in FIRST:
                b[t].update(note=ev[-1]['text'],memoTag=tag[r['masks'][0]],noteTag=tag[r['masks'][1]])
        tails[n]=successor(p,n,{t:b[t] for t in 'RF'})
        cities[n]=dict(name=h['city']['name'],model=h['model'],source=service,
                       branches=b,flags=criteria(b))
    need(rawfiles==set((OUT/'raw').rglob('*.json')),'Extra turns')
    extra=split_check(p)
    need(get(OUT/'split/plan.json')['at']>=max(get(f)['at'] for f in rawfiles),'Split chronology')
    return dict(cities=cities,stats=score(cities),extra=extra),tails


def offline(data):
    def web(ext):
        return (ROOT/f'web/agency36.{ext}').read_text('utf-8')
    content=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    base=web('html').replace('<link rel="stylesheet" href="agency36.css">','<style>'+web('css')+'</style>')
    return base.replace('<script src="agency36.js"></script>','<script>window.NOUS36='+content+';</script>\n<script>'+web('js')+'</script>')


def archive(build=False):
    data,tails=audit()
    sources={f.relative_to(ROOT).as_posix():sha(f) for f in sorted(OUT.rglob('*.json'))
             if f.parent.name!='next' and f.name not in ('play.json','scores.json','files.json')}
    stats=dict(data['stats'],extra={key:data['extra'][key] for key in ('counts','volga')})
    items={OUT/'files.json':sources,OUT/'scores.json':stats,OUT/'play.json':data}
    items.update({OUT/f'next/{k}.json':v for k,v in tails.items()})
    for f,val in items.items():
        if build and not f.exists(): save(f,val)
        need(f.exists() and get(f)==val,'Mismatch '+str(f))
    return data


if __name__=='__main__':
    data=archive('--build' in sys.argv)
    print(get(OUT/'scores.json'))
    for c in data['cities'].values():
        print(c['name'],c['flags'])
    if '--page' in sys.argv:
        (ROOT/'NOUS-36.html').write_text(offline(data),encoding='utf-8',newline='\n')
    if '--build' not in sys.argv:
        need((ROOT/'NOUS-36.html').read_text('utf-8')==offline(data),'Viewer mismatch')
