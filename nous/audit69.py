"""Additional measurements only. No proposal or choice is re-opened."""
from . import vault69 as v,reflect69 as change,sol68
from .life65 import sha,save,read,check,digest

OUT=v.OUT/'audit.json'
def comparison(a,b):
    removed=[j for j,(x,y) in enumerate(zip(a,b,strict=True)) if x['buy'] and not y['buy']]
    added=[j for j,(x,y) in enumerate(zip(a,b,strict=True)) if not x['buy'] and y['buy']]
    return dict(removed=len(removed),added=len(added),lost=sum(a[j]['risk'] for j in removed),
        gained=sum(a[j]['risk'] for j in added),delta=round(sum(y['net']-x['net'] for x,y in zip(a,b,strict=True)),4))

def look(write=False):
    lock=read(v.LOCK)
    stop=read(v.STOP)
    check(sha(v.LOCK)==stop['lock'] and sha(v.OUT/'play.json')==stop['play'],'life seal')
    before=v.history()
    rule=lock['selection']['proposal']['edit']
    fn=change.compile_rule(rule)
    a=v.shadow(sol68.choose,before,False)
    b=v.shadow(fn,before,False)
    c=v.shadow(fn,before,False,False)
    check(digest(a)==lock['selection']['prior']['trace'],'archive baseline')
    check(digest(b)==lock['selection']['probe']['result']['trace'],'archive proposed')
    h=v.origin()['state']['monitor']['history']
    rev=lock['selection']['proposal']
    frozen=[]
    for i,rec in enumerate(h):
        u=rec[1]
        if i>=16 and ((change.features(rec[0],h[:i])[rule['key']]<=rule['level'])==(rule['side']=='le')):
            u=rule['action']
        frozen.append(v.cost(u,before[i-160]['pay'],0))
    single=comparison(a[-144:],frozen[-144:])
    check(single['removed']+single['added']==rule['changed'],'one-step interpretation')
    # Resume both policies at the precise same boundary following the first 16 records.
    warm=[v.prev.memory(row['x'],row['actions']['sol'],row['pay'][row['actions']['sol']]) for row in before[:-144]][-160:]
    budget=a[-145]['end']
    rolling=[]
    for t,row in enumerate(before[-144:],593):
        left=v.book(t,budget)
        u=v.choose(fn,warm,row['x'],t,left)
        v.prev.advance(warm,v.prev.memory(row['x'],u,row['pay'][u]))
        budget=left-u
        rolling.append(v.cost(u,row['pay'],left))
    coupled=comparison(a[-144:],rolling)
    tape=read(v.OUT/'play.json')['tape']
    seq=[dict(x=z['x'],pay=read(v.OUT/'life'/f"{z['t']:04}.json")['prices'][str(z['depth'])]) for z in tape]
    expired=v.shadow(fn,seq,True,False)
    live=[z['arms']['main'] for z in tape]
    alternate=[z['arms']['edit'] for z in tape]
    reps=read(v.OUT/'replicas.json')
    check(sha(v.OUT/'replicas.json')==stop['repeats'],'repeats')
    from . import season69,future69
    prices=[read(v.frame(z['t']))['prices'] for z in tape]
    trials=[]
    for replica in reps:
        cases=season69.schedule(replica['seed'])
        batch=[dict(x=z['panel'],pay=p[str(z['depth'])]) for z,p in zip(cases,prices,strict=True)]
        new=future69.score(v.shadow(fn,batch,True),replica['start']-1,replica['end'])
        base=replica['policies']['prior']
        trials.append(dict(seed=replica['seed'],prior=base['all']['net'],edit=new['all']['net'],
           delta=round(new['all']['net']-base['all']['net'],4),first=base['first'],newfirst=new['first'],
           early=base['front']['useful'],newearly=new['front']['useful'],bad=new['front']['bad'],
           saved=base['quiet']['tests']-new['quiet']['tests'],lost=base['danger']['useful']-new['danger']['useful']))
    record=dict(priorwins=sum(a['delta']<0 for a in trials),editwins=sum(a['delta']>0 for a in trials),
        mean=round(sum(a['delta'] for a in trials)/len(trials),5))
    result=dict(replicas=trials,advantages=record,parent=sha(v.STOP),source=sha(v.ROOT/'nous/audit69.py'),samples=rev['samples'],
        single=single,coupled=coupled,total=comparison(a,b),last=comparison(a[-160:],b[-160:]),
        archive_expiring=comparison(a,c),future=comparison(live,alternate),future_expiring=v.stats(expired),
        archive=[[z['buy'],y['buy'],round(y['net']-z['net'],5),int(z['risk'])] for z,y in zip(a,b,strict=True)],
        future_delta=[round(y['net']-x['net'],4) for x,y in zip(live,alternate,strict=True)])
    if write:save(OUT,result)
    check(read(OUT)==result,'audit')
    return result
if __name__=='__main__':
    import sys
    d=look('--write' in sys.argv)
    print({k:v for k,v in d.items() if k not in ('archive','future_delta','replicas')})
