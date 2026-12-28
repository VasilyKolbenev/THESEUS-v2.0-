"""Audit and mask choices before scoring."""
import sys
from .thread28 import *

def validate():
    m=read(PLAN)
    old=read(OUT/'before-collision.json')
    check(m['files']==inputs() and sha(OUT/'before-collision.json')==m['previous'],'Version')
    check(sha(ROOT/'PROTOCOL-28-TIE.md')==m['amendment'],'Amendment')
    for k in ('authors','trials','at'):check(m[k]==old['plan'][k],'Assignment')
    check(ideas(m)==old['ideas'],'Ideas')
    t=table(m)
    check(old['at']<=m['changed']<=t['at'],'Order')
    check(t['cards']['2']==t['cards']['3'] and len(set(t['cards'].values()))==3,'Tie')
    ss=list(m['trials'].values())
    check(len(ss)==len({x['mask'] for x in ss})==16,'Roster')
    check({(x['n'],x['a']) for x in ss}=={(n,a) for n in IDS for a in ARMS},'Conditions')
    for x in ss:
        check(sorted(x['order'])==list(IDS),'Sources')
        if x['a']=='M':check(x['trace']==x['n'],'Trace')
        elif x['a']=='S':check(x['trace']!=x['n'],'False trace')
        else:check(x['trace'] is None,'Hidden')
    check({x['trace'] for x in ss if x['a']=='S'}==set(IDS),'Permutation')
    for k,levels in [('a',ARMS),('n',IDS)]:
        for i in levels:
            check({x['order'].index(x['n']) for x in ss if x[k]==i}==set(range(4)),'Balance')
    return m,t

def seal():
    m,t=validate()
    items={}
    check(set(p.name for p in (OUT/'raw').iterdir())==set(m['trials']),'Unexpected sessions')
    for code,x in m['trials'].items():
        ev=history(t,code)
        check(len(ev)==2,'Incomplete')
        op=ev[0]['op']
        i=str(x['order'][ABC.index(op)]) if op in list(ABC) else None
        items[x['mask']]=dict(base=t['ideas'][i]['text'] if i else '—',added=ev[0]['value'])
    files={p.relative_to(OUT).as_posix():sha(p) for d in ['ideas','raw'] for p in sorted((OUT/d).glob('*/*.json'))}
    return dict(table=sha(TABLE),files=files,items=dict(sorted(items.items())))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    data=seal()
    if not (OUT/'lock.json').exists():save(OUT/'lock.json',data)
    check(read(OUT/'lock.json')==data,'Lock')
    for mask,row in data['items'].items():print(mask,row['base'][:29],row['added'],sep=' | ')
