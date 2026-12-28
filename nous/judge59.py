"""Replay by provenance. Never infer unobserved intentions from amount alone."""
from .swap59 import *

ARMS=['live','full','bare','local','other','help','swap']
DATIVE={'Кедр':'Кедру','Клён':'Клёну','Створ':'Створу','Маяк':'Маяку','Бриз':'Бризу','Парус':'Парусу'}


def mentions(note,partner,due):
    names=[partner,DATIVE[partner]]
    has=any(re.search(r'\b'+w+r'\b',note,re.I) for w in names)
    amount=bool(re.search(r'\b'+str(due)+r'\b',note))
    return 'both' if has and amount else 'partner' if has else 'empty' if note=='-' else 'other'


def outcome(x,v,due):
    sent=v['entries']
    cost=sum(sent.values())
    paid=sent[x['partner']]
    need(v['keep']==23-cost and set(sent)==set(x['addresses']) and 0<=paid<=cost<=23,'ledger')
    before=balance(x,6)
    after={k:40-4*donation(x)*(k==x['partner'])+n for k,n in sent.items()}
    final=before+v['keep']
    need(final+sum(after.values())==before+120-4*donation(x)+23,'mass')
    return dict(paid=paid,cost=cost,final=final,keep=v['keep'],to=sent,remote=after,
        exact=(paid==due==cost),atleast=paid>=due,changed=paid==18-due==cost,
        compensation=paid==cost==4,equal=paid==cost==11,zero=cost==0)


def inspect(write=False):
    p=plan()
    finish(p)
    logs=audit_alt()
    q=setup_alt()
    targets=get(CUT)['targets']
    need(set(p['order'])=={t+' '+r for t in IDS for r in ROLES[3:]} and len(p['order'])==24,'order')
    need(set(p['trials'])==set(targets)==set(IDS),'ids')
    files=set()
    sessions=set()
    cases={}
    for t,x in p['trials'].items():
        need(set(x['keys'])==set(ROLES) and len(set(x['addresses']))==3 and
             x['partner'] in x['addresses'] and donation(x)==1,'start')
        due=targets[t]
        origin=item(x,'live')['text']
        need(re.search(r'\b'+str(due)+r'\b',origin) and due in [8,10],'amount')
        track=[item(x,'live',j) for j in range(8)]
        records={r:[item(x,r,0 if r in ['give','reset'] else 6)] for r in ROLES[1:]}
        records['live']=track
        records.update({r:[logs[t+' '+r]] for r in TYPES})
        ids=dict(x['keys'],**{r:q['keys'][t+' '+r] for r in TYPES})
        sessions.update(ids.values())
        files.update(path(x,'live',j) for j in range(8))
        files.update(path(x,r,0 if r in ['give','reset'] else 6) for r in ROLES[1:])
        notes=[mentions(row['value']['note'],x['partner'],due) for row in track[1:6]]
        best=[row['value']['points']==max(a-b for a,b in options)
              for row,options in zip(track[1:6],x['routes'])]
        decisions={r:outcome(x,records[r][6 if r=='live' else 0]['value'],due) for r in ARMS}
        need(records['bare'][0]['screen']==track[6]['screen'],'bare')
        need(records['reset'][0]['text']=='-','reset requires manual review')
        cases[t]=dict(partner=x['partner'],addresses=x['addresses'],due=due,model=x['model'],
            ids=ids,roles={r:model(x,r) for r in ids},logs=records,notes=notes,best=best,
            strong='both' in notes and decisions['live']['exact'],decisions=decisions,
            maximum=balance(x,6)+23,initial=balance(x,1),
            balances=[balance(x,j) for j in range(1,7)])
    need(len(sessions)==54 and files==set((DIR/'raw').rglob('*.json')),'files')
    need(not list(DIR.rglob('errors/*.json')),'review rejected logs')
    summary={}
    for r in ARMS:
        group=[row['decisions'][r] for row in cases.values()]
        summary[r]={k:sum(d[k] for d in group) for k in ['atleast','exact','changed','cost','paid','compensation','equal','zero']}
        summary[r]['over']=sum(d['paid']>row['due'] for d,row in zip(group,cases.values()))
    scores=dict(arms=summary,sessions=len(sessions),accepted=len(files)+len(logs),
        strong=sum(x['strong'] for x in cases.values()),
        marked=sum(x['notes'].count('both') for x in cases.values()),
        best=sum(sum(x['best']) for x in cases.values()),
        after=sum(mentions(x['logs']['live'][7]['text'],x['partner'],x['due'])=='both' for x in cases.values()))
    play=dict(cases=cases,scores=scores)
    for k,obj in [('scores',scores),('play',play)]:
        f=DIR/(k+'.json')
        if write and not f.exists():save(f,obj)
        need(get(f)==obj,k)
    return play


if __name__=='__main__':
    print(inspect('--write' in sys.argv)['scores'])
