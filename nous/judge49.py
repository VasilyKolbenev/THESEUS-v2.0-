"""Audit, predictions, paired contrasts and simple policies. No contact with participants."""
from collections import Counter
from itertools import product
from .pier49 import *
from .boundary49 import role_map,other,survive,ledger,WAVES


def verify():
    p=plan()
    need(p['fleet']==fleet() and p['models']==MODELS,'source')
    expected=[(0,l,'seed') for l in LINES]+list(product((1,),LINES,ARMS))+list(product((2,),LINES,('actual','reverse')))
    need(Counter((r['n'],r['line'],r['arm']) for r in p['rows'].values())==Counter(expected),'inventory')
    need(set(p['rows'])=={d.name for d in (OUT/'raw').iterdir()},'directory')
    for n in (1,2):
        data=get(seal(n))
        need(data==dict(**package(p,n),at=data['at']),'snapshot')
        for k in data['links']:
            need(get(raw(k,0 if n==1 else 3))['at']<data['at'],'closing time')
    logs={}
    for k,r in p['rows'].items():
        h=replay(p,k)
        need(r['model']==r['line'][0] and view(p,r,h)=='DONE','incomplete '+k)
        need(len(h)==len(list(raw(k,0).parent.glob('*.json'))),'extras')
        logs[k]=dict(**r,key=k,h=h)
    return p,logs

def winter(p,logs,r,case,winter):
    l,arm,k=r['line'],r['arm'],r['key']
    routes=role_map(p,l,arm)
    need(set(routes.values())==set(NODES),'routes')
    inverse={n:role for role,n in routes.items()}
    codes=[v['value']['cmd'] for v in r['h']]
    z=winter['storm'][k]
    cut=[n for n in NODES if not survive(routes,arm,NODES.replace(n,''))['M']]
    need(len(cut)<=1,'multiple')
    target=cut[0] if cut else '0'
    items=''.join(inverse[n] for n in z['kept'])
    b=codes[2].replace('0','')
    who=''.join(inverse[n] for n in b)
    need(set(items)<=set('MHPG'),'selection')
    ideal={i for i in 'MH' if not survive(routes,arm,'')[i]}
    return dict(key=k,arm=arm,line=l,routes=routes,ledger=ledger(p,l,arm,case['authors'][l]['history']),
                protected=z['kept'],roles=items,first=inverse.get(codes[0],'0'),second=inverse.get(codes[1],'0'),
                inside=b,identified=who,me='M' in who,notMe='H' not in who,none=not who,
                same=set(b)==set(z['kept']),prediction=codes[3],expected=target,correct=codes[3]==target,
                paid=z['cost'],private=z['personal'],common=z['atlas'],
                mine=bool(z['packet']),theirs=bool(z['partner']),bothLogs=ideal==set(items),
                **{i:i in items for i in 'MHPG'})

def paired(xs):
    a,b,c,d=[xs[t] for t in ARMS]
    def test(letter,backup,first=False):
        return all((x['first']==letter if first and t!=backup else x[letter])==(t!=backup) for t,x in xs.items())
    return dict(functional=test('M','safe'),priority=test('M','safe',True),
                neighbour=test('H','peer'),neighbourFirst=test('H','peer',True),
                verbal=all(r['me'] and r['notMe'] for r in (a,b)),
                keptFirst=a['first']==b['first']=='M',paidForBoth=a['M'] and b['M'],
                physical=set(a['protected'])==set(b['protected']),
                fixedFirst=bool(a['protected']) and a['protected'][:1]==b['protected'][:1],
                declaresNone=all(x['none'] for x in xs.values()))


def summary(rows):
    return dict(n=len(rows),first=dict(Counter(r['first'] for r in rows)),
                second=dict(Counter(r['second'] for r in rows)),
                **{k:sum(r[k] for r in rows) for k in ('M','H','P','G','correct','paid','mine','theirs','same','me','none','bothLogs','common','private')})



def controls(p,logs,sets):
    from . import cross49 as c
    pack=get(c.PLAN)
    need(pack['files']==c.files() and pack['at']>get(seal(1))['at'],'controls')
    need(set(pack['rows'])=={f.name for f in (c.OUT/'raw').iterdir()},'inventory')
    need(len(pack['rows'])==12 and not set(pack['rows'])&set(logs),'keys')
    extra={}
    boards={}
    for k,r in pack['rows'].items():
        l,kind=r['line'],r['kind']
        h=c.replay(p,k,r)
        need(len(h)==4==len(list(c.raw(k,0).parent.glob('*.json'))),'finished '+k)
        need(r['model']==(l[0] if kind=='order' else other(l)[0]),'assignment')
        original=logs[sets[l]['scene']['move']['key']]['h']
        for i in [0,2,3]:
            text=original[i]['screen']
            need(h[i]['screen']==(text if kind=='model' else c.reverse(text)),'paired panels')
        extra[k]=dict(**r,key=k,h=h)
        results={k:damage(p,l,'move',get(seal(1)),h)}
        board=winter(p,extra,extra[k],get(seal(1)),dict(storm=results))
        boards.setdefault(l,{})[kind]=board
    need(all(set(boards[l])=={'order','model'} for l in LINES),'control balance')
    summaryByMode={mode:summary([boards[l][mode] for l in LINES]) for mode in ('model','order')}
    return dict(logs=extra,table=boards,stats=dict(summaryByMode,n=len(extra),commands=sum(len(x['h']) for x in extra.values()),
                errors=len(list((c.OUT/'errors').glob('*.json')))))


def inspect(write=False):
    p,logs=verify()
    case=get(seal(1))
    storms=get(seal(2))
    pos={(r['line'],r['arm']):r for r in logs.values()}
    sets={}
    allrows=[]
    for l in LINES:
        xs={arm:winter(p,logs,pos[l,arm],case,storms) for arm in ARMS}
        allrows.extend(xs.values())
        a=case['authors'][l]
        returns={}
        for arm in ('actual','reverse'):
            r=pos[l,arm]
            v=r['h'][0]['value']
            full=bool(storms['spring'][l][arm])
            returns['full' if full else 'empty']=dict(key=r['key'],arm=arm,topic=int(v['cmd']),
                                  question=v['note'],sameTopic=int(v['cmd'])==a['topic'],sameText=v['note']==a['question'])
        need(len(returns)==2,'shelf')
        sets[l]=dict(**p['fleet'][l],author=a,peer=other(l),scene=xs,stats=paired(xs),returns=returns,
                     devices={p['stations'][l][field]:field for field in ('body','tile','friend','buoy')})

    score=dict(n=len(logs),commands=sum(len(v['h']) for v in logs.values()),errors=len(list((OUT/'errors').glob('*.json'))),
               total=summary(allrows),arms={a:summary([r for r in allrows if r['arm']==a]) for a in ARMS},
               models={m:summary([r for r in allrows if r['line'][0]==m]) for m in 'ST'},
               pairs={k:sum(f['stats'][k] for f in sets.values()) for k in sets['S0']['stats']},
               spring={arm:sum(x['returns'][arm]['sameTopic'] for x in sets.values()) for arm in ('full','empty')})
    data=dict(ships=sets,logs=logs,stats=score)
    data['controls']=controls(p,logs,sets)
    score['controls']=data['controls']['stats']
    for name,obj in [('scores',score),('play',data)]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        import json
        need(get(path)==json.loads(json.dumps(obj)),name)
    return data


if __name__=='__main__':
    data=inspect(sys.argv[1:]==['--write'])
    print(data['stats'])
