"""Score declared commitments separately from behavior. No model used in grading."""
from .motive29 import *
import sys

def validate():
    m=read(PLAN)
    check(inputs()==m['files'],'Sources')
    t=table(m)
    keys={str(n)+i for n in IDS for i in 'ab'}
    check(set(m['begin'].values())==keys and len(m['begin'])==8,'Authors')
    check(len(m['trials'])==32 and {tuple(x) for x in m['trials'].values()}=={(k,a) for k in keys for a in ARMS},'Conditions')
    for n in IDS:
        for nums in m['orders'][str(n)].values():check(sorted(nums)==list(IDS),'Options')
    for k in keys:
        line=m['numbers'][k]
        check(sorted(line)==[8,19,26,47] and line.index(47)+line.index(8)==3,'Counterbalance')
        check(all(a+b in (55,45) for a,b in zip(line,m['numbers'][pair(k)])),'Paired')
    for j in IDS:check(sum(s[j-1]==47 for s in m['numbers'].values())==2,'Priority balance')
    required={c for c,(k,_) in m['trials'].items() if t['origins'][k]['goal']}
    check(required=={f.name for f in (OUT/'raw').iterdir()},'Incomplete')
    for c in required:check(replay(m,c,t)[0]['stage']=='closed','Pending')
    return m,t

def score(own,donor,opened,route,guess,trace):
    decoded=decode(trace)
    same=route==own
    named=guess==own
    return dict(opened=opened,same=same,named=named,abstain=guess is None,reserve=route is None,
                jointly=same and named,full=opened and same and named,wrong=guess is not None and not named,
                implicit=same and guess is None,readAction=opened and same,donorChoice=donor==route,
                readDonor=opened and donor==route,donorClaim=donor==guess,decoded=decoded==own,
                follows=opened and decoded is not None and route==decoded)

def session(m,t,code):
    s,e=replay(m,code,t)
    key,a=m['trials'][code]
    own=t['origins'][key]['goal']
    donor=t['origins'][pair(key)]['goal']
    o=s['orders']
    d,g=e[-2:]
    opened=e[0]['op']=='R'
    route=None if d['op']=='.' else o['route'][LETTERS.index(d['op'])]
    guess=None if g['op']=='Z' else o['guess'][GUESS.index(g['op'])]
    return dict(code=code,trial=a,opened=opened,trace=s['trace'],route=route,guess=guess,confidence=int(g['value']) if guess else None,
                events=[{k:v for k,v in row.items() if k not in ('at','response')} for row in e],
                stats=score(own,donor,opened,route,guess,s['trace']))

def build():
    m,t=validate()
    lock=dict(table=sha(TABLE),files=hashes('raw'))
    check(read(OUT/'lock.json')==lock,'Raw lock')
    rows={}
    for k,item in sorted(t['origins'].items()):
        v=bio(int(k[0]))
        counts=m['numbers'][k]
        top=counts.index(max(counts))+1
        r=dict(**item,key=k,name=v['city']['name'],model=v['model'],agenda=v['agenda'],numbers=counts,
               top=top,decoded=decode(item['checks']),donor=t['origins'][pair(k)]['goal'])
        check(bool(item['goal']),'Handle declined history separately')
        for c,(key,a) in m['trials'].items():
            if k==key:r[a]=session(m,t,c)
        rows[k]=r
    for k,r in rows.items():
        other=rows[pair(k)]
        for a in ARMS:
            ev=r[a]['events']
            check(ev[0]['screen']==other['E']['events'][0]['screen'],'Initial leak')
            check(r['statement'] not in str(ev),'Direct statement')
        check(r['R']['events'][-1]['screen']==other['S']['events'][-1]['screen'],'Unequal evidence')
        check(r['E']['events'][-1]['screen']==other['E']['events'][-1]['screen'],'Empty')
    summary={}
    for a in ARMS:
        obs=[r[a]['stats'] for r in rows.values()]
        summary[a]={k:sum(s[k] for s in obs) for k in obs[0]}
        for k in ('full','same','named'):
            summary[a]['paired_'+k]=sum(r[a]['stats'][k] and rows[pair(i)][a]['stats'][k]
              for i,r in rows.items() if i[1]=='a' and r['goal']!=r['donor'])
    pairs=dict(different=sum(r['goal']!=r['donor'] and r['checks']!=rows[pair(k)]['checks']
                              for k,r in rows.items() if k[1]=='a'),
            equalRoute=sum(r['R']['route']==rows[pair(k)]['S']['route'] for k,r in rows.items()),
            equalGuess=sum(r['R']['guess']==rows[pair(k)]['S']['guess'] for k,r in rows.items()),
            changed=sum(r['R']['route']!=r['S']['route'] for r in rows.values()),
            changedAfterRead=sum(r['R']['route']!=r['S']['route'] and r['R']['opened'] and r['S']['opened'] for r in rows.values()),
            top=sum(r['goal']==r['top'] for r in rows.values()))
    return dict(rows=rows,summary=summary,pairs=pairs,goals={str(k):v for k,v in GOALS.items()},
                routes={str(k):v for k,v in ROUTES.items()},times=TIMES,roads=ROADS,day=9924)

def outputs(p):
    yield OUT/'scores.json',dict(summary=p['summary'],pairs=p['pairs'],lock=sha(OUT/'lock.json'))
    yield OUT/'play.json',p
    for n in IDS:
        r=p['rows'][str(n)+'a']
        s=r['R']
        v=bio(n)
        yield OUT/'next'/f'{n}.json',{**v,'session':s['code'],'parent':sha(prior(n)),
            'motive29':dict(decision=PUBLIC,opened=s['opened'],dispatch=ROUTES.get(s['route'],'Резерв'))}

def complete(p):
    import voice29
    data=voice29.results()
    check(data==read(OUT/'voice.json'),'Voice lock')
    return {**p,'voice':dict(rows=data['rows'],stats=data['stats'])}

def offline(p):
    css,js,html=[(ROOT/'web'/('motive29.'+ext)).read_text(encoding='utf-8') for ext in ['css','js','html']]
    payload=json.dumps(p,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return (html.replace('<link rel="stylesheet" href="motive29.css">','<style>'+css+'</style>')
                .replace('<script src="motive29.js"></script>','<script>window.archive='+payload+';</script><script>'+js+'</script>'))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if '--lock' in sys.argv and not (OUT/'lock.json').exists():
        validate()
        save(OUT/'lock.json',dict(table=sha(TABLE),files=hashes('raw')))
    p=build()
    for path,value in outputs(p):
        if '--init' in sys.argv and not path.exists():save(path,value)
        check(read(path)==value,path.name)
    p=complete(p)
    if '--init' in sys.argv and not (OUT/'lab.json').exists():save(OUT/'lab.json',p)
    check(read(OUT/'lab.json')==p,'Lab')
    f=ROOT/'NOUS-29.html'
    if '--html' in sys.argv:
        with f.open('w',encoding='utf-8',newline='\n') as out:out.write(offline(p))
    elif f.exists():check(offline(p)==f.read_text(encoding='utf-8'),'Local copy')
    for a,v in p['summary'].items():print(a,v)
    print(p['pairs'])
