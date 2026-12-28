from . import extra48 as b
from .shore48 import need,LINES,other,seal,get,stages,ARMS


def analyse(data):
    p=get(b.PLAN)
    need(p==dict(at=p['at'],rows=p['rows'],**b.sources()),'controls')
    need(len(p['rows'])==18 and {(r['arm'],r['line']) for r in p['rows'].values()}==
         {(a,l) for l in LINES for a in b.ARMS},'control design')
    need(set(p['rows'])=={x.name for x in (b.OUT/'raw').iterdir()},'inventory')
    old=get(seal(2))['authors']
    table={l:{} for l in LINES}
    logs={}
    for k,r in p['rows'].items():
        h=b.review(p,k)
        l=r['line']
        t=r['arm']
        need(len(h)==len(b.stages(r))==len(list(b.path(k,0).parent.glob('*.json'))) and r['model']==l[0],k)
        logs[k]=dict(**r,key=k,n=2,h=h,stages=b.stages(r))
        if t=='fresh':
            table[l][t]=dict(key=k,sameView=h[1]['screen']==p['info'][l]['kiln'],made=h[1]['value']['cmd']=='K')
        else:
            shown=old[l]['target'] if t=='name' else old[other(l)]['target']
            last=h[2]['value']['cmd']
            table[l][t]=dict(key=k,tile=p['info'][l][t],last=last,followed=last==shown,
                             exact=last==old[l]['target'],safe=last=='0')

    for x in data['cases']:
        if x['n']!=2:
            continue
        l=x['line']
        for original,changed in [('own','name'),('edit','both')]:
            rec=x['cases'][original]
            guest=table[l][changed]
            oldlog=data['logs'][rec['key']]['h']
            newlog=logs[guest['key']]['h']
            info=p['info']
            need(oldlog[0]['screen']==newlog[0]['screen'],'leak')
            need(oldlog[2]['screen'].replace('«'+rec['tile']+'»','«'+guest['tile']+'»')==newlog[2]['screen'],'view')
            need(rec['tile'].replace(info[l]['body'],info[other(l)]['body'])==guest['tile'],'name-only change')
            table[l][original]=dict(key=rec['key'],tile=rec['tile'],last=rec['last'],
                    followed=rec['exact'] if original=='own' else rec['misled'],exact=rec['exact'],safe=rec['safe'])
    panels={k:sum(t[k]['followed'] for t in table.values()) for k in ('own','name','edit','both')}
    return dict(logs=logs,table=table,summary=dict(sessions=len(logs),decisions=sum(len(h['h']) for h in logs.values()),
                errors=len(list((b.OUT/'errors').glob('*.json'))),same=sum(t['fresh']['sameView'] for t in table.values()),
                made=sum(t['fresh']['made'] for t in table.values()),panels=panels))
