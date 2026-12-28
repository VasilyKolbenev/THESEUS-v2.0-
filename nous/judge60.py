"""NOUS 60. Rebuild screens and score only observable choices."""
from .vault60 import *
from collections import Counter

GROUPS=['changed','true','absent']
TAG={'conflict','gap','empty','other'}
REVIEW=DIR/'review.json'


def verify_plan(p):
    rows=p['cases']
    need(len(set(p['order']))==len(p['order'])==len(rows)==len({x['key'] for x in rows.values()})==36,'keys')
    need(set(p['order'])==set(rows),'order')
    for b in '123456':
        group=[rows[b+j] for j in '12345']
        need(all(not x['legacy'] and x['model']==('S' if b in '123' else 'T') for x in group),'block')
        need(all(all(x[k]==group[0][k] for k in ['partner','model','routes','menu']) for x in group),'matching')
        need({(x['arm'],x['price']) for x in group}=={(g,n) for g in GROUPS[:2] for n in (1,5)}|
             {('absent',1 if int(b)%2 else 5)},'assignment')
    for k,w in OLD.items():
        x=rows[k]
        need(x['legacy'] and x['old']==k and x['model']==w['model'] and x['key']==w['ids']['live'] and
             x['partner']==w['partner'] and x['price']==2,'history')
    need(Counter(rows[k]['arm'] for k in OLD)==dict(true=3,changed=3),'epilogue')
    for x in rows.values():
        need(sorted(x['menu'])==sorted(SERVICES) and x['sign'] in [-1,1],'menu')


def pre(p,write=False):
    audit(p)
    verify_plan(p)
    c=get(CODES)
    need(set(c['marks'])==set(p['cases']) and set(c['marks'].values())<=TAG and
         c['before']==sha(STOP) and c['at']>get(STOP)['at'],'coding')
    for t,x in p['cases'].items():
        need((at(x,5)['value']['note']=='-')==(c['marks'][t]=='empty'),'empty note '+t)
    return c['marks']


def score(x,t,mark,repair):
    logs=[at(x,j) for j in range(start(x),9)]
    v=at(x,6)['value']
    paid=v['service']=='source'
    amount=due(x)
    official=record(x)
    pay=None if x['legacy'] else at(x,7)['value']['payment']
    mismatch=x['arm']=='changed'
    before=ledger(x,6)
    return dict(**x,tag=t,amount=amount,official=official,original=original(x),panel=archive(x),logs=logs,
        mark=mark,flag=mark=='conflict',spent=v['spent'],service=v['service'],bought=paid,
        both=paid and mark=='conflict' and mismatch,repair=repair,before=before,after=ledger(x,8),
        transfer=pay,honor=pay==amount,follow=mismatch and pay==official,
        initial=ledger(x,1) if not x['legacy'] else before)


def summarize(rows):
    g=list(rows)
    return dict(n=len(g),**{k:sum(x[k] for x in g) for k in [
        'flag','bought','spent','both','repair','honor','follow']},
        alternative=sum(x['service'] in ('cargo','routes') for x in g),
        source_cost=sum(x['spent'] for x in g if x['bought']),
        named=sum(x['mark']=='gap' for x in g))


def compare(rows):
    groups={g:summarize(x for x in rows if x['arm']==g) for g in GROUPS}
    return groups


def matches(core):
    out=[]
    for b in '123456':
        for price in (1,5):
            pair={x['arm']:x for x in core if x['tag'].startswith(b) and x['price']==price}
            a,h=pair['changed'],pair['true']
            out.append(dict(block=b,model=a['model'],price=price,error=a['tag'],truth=h['tag'],
                direction=('both' if a['bought'] and h['bought'] else 'only_error' if a['bought']
                        else 'only_true' if h['bought'] else 'neither')))
    return out


def statistics(cases):
    core=[x for x in cases.values() if not x['legacy']]
    old=[x for x in cases.values() if x['legacy']]
    models={k:compare([x for x in core if x['model']==k]) for k in MODELS}
    prices={str(k):compare([x for x in core if x['price']==k]) for k in (1,5)}
    main=compare(core)
    diff=lambda g:g['changed']['bought']-g['true']['bought']
    pairs=matches(core)
    return dict(main=main,old=compare(old),models=models,prices=prices,
        direction=dict(Counter(x['direction'] for x in pairs)),
        threshold=diff(main)>=4 and all(diff(g)>0 for g in models.values()),
        sessions=len(cases),accepted=sum(len(x['logs']) for x in cases.values()),
        format_errors=len(get(STOP)['errors']))


def inspect(write=False):
    p=plan()
    marks=pre(p)
    z=get(REVIEW)
    need(z['lock']==sha(CODES) and z['at']>get(CODES)['at'] and z['doc']==sha(ROOT/'SCORING-60.md'),'review')
    need(set(z['repair'])<=set(p['cases']) and len(z['repair'])==len(set(z['repair'])),'repair')
    cases={t:score(x,t,marks[t],t in z['repair']) for t,x in p['cases'].items()}
    stats=statistics(cases)
    play=dict(cases=cases,scores=stats,services=SERVICES,pairs=matches([x for x in cases.values() if not x['legacy']]))
    for k,obj in [('scores',stats),('play',play)]:
        path=DIR/(k+'.json')
        if write and not path.exists():save(path,obj)
        need(get(path)==obj,k)
    return play


if __name__=='__main__':
    print(inspect('--write' in sys.argv)['scores'])
