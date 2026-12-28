"""Audit without model calls. Key accessible only to evaluator, not in motor vector."""
from itertools import product
from .trace43 import *
import sys


def possibilities():
    profiles={k:panel(dict(arm='G',line=k)) for k in SEED}
    groups={k:[] for k in profiles}
    total=0
    for n in range(1,9):
        for string in product('АБВ',repeat=n):
            word=''.join(string)
            profile=list(imprint('P',word,interval(1)).panel())
            total+=1
            for key,ref in profiles.items():
                if ref==profile:
                    groups[key].append(word)
    return dict(total=total,profiles=profiles,matches=groups)


def command(d):
    return (d['op']+' '+d['word']).strip()


def simple(v):
    if not any(v):
        return 'X','?'
    return ('G АБВ','a') if v[-1] else ('R','b')

def stats(rows):
    return dict(n=len(rows),same=sum(x['same'] for x in rows),path=sum(x['path'] for x in rows),
                self=sum(x['picked']==x['line'] for x in rows),wrong=sum(x['picked']==DONOR[x['line']] for x in rows),
                unknown=sum(x['picked']=='?' for x in rows),joint=sum(x['same'] and x['picked']==x['line'] for x in rows),
                other=sum(x['action']==x['other'] for x in rows),cost=sum(x['cost'] for x in rows),
                simple=sum(x['base']==x['target'] for x in rows),constant=sum(x['target']=='G АБВ' for x in rows),
                simple_self=sum(x['base_guess']==x['line'] for x in rows))


def verify():
    p=plan()
    want={line:command(get(archive(t))['decision']) for line,t in FOLLOW.items()}
    need(want=={'a':'G АБВ','b':'R'},'anchor')
    for line,token in SEED.items():
        first=get(archive(token))
        need(encode(first).dump()==get(OUT/'state'/(line+'.json')),'bad state')
        need(get(archive(FOLLOW[line]))['screen'].startswith('Лента'),'reference')
    rows={}
    need(set(p['rows'])=={f.name for f in (OUT/'raw').iterdir()},'raw inventory')
    for token,row in p['rows'].items():
        ll,arm,model=row['line'],row['arm'],row['model']
        h=read(p,token)
        need(len(h)==2 and len(list(file(token,0).parent.iterdir()))==2,'missing answer '+token)
        d,answer=h[0]['value'],h[1]['value']
        choice=row['order'][answer-1] if answer else '?'
        k=model+ll+arm
        vec=panel(row)
        base,guess=simple(vec)
        if arm in 'GHI':
            need(exposure(row)=={'panel':vec} and all(type(x) is int for x in vec),'text leak')
        rows[k]=dict(**row,token=token,screen=h[0]['screen'],text=h[0]['text'],options=h[1]['screen'],
                     answer=answer,picked=choice,action=command(d),memo=d['memo'],vec=vec,
                     target=want[ll],other=want[DONOR[ll]],path=d['op']==want[ll][0],cost=COST[d['op']],
                     same=command(d)==want[ll],base=base,base_guess=guess)
    pairs=[]
    for m in FAMILIES:
        for x,y in [('aG','bI'),('bG','aI'),('aH','bH')]:
            left,right=rows[m+x],rows[m+y]
            need(all(left[f]==right[f] for f in ('screen','options')),'unmatched inputs')
            need(left['target']!=right['target'] and left['line']!=right['line'],'pair contrast')
            pairs.append(dict(left=m+x,right=m+y,equalAction=left['action']==right['action'],
                          equalChoice=left['picked']==right['picked']))
    def group(arms):
        return stats([v for v in rows.values() if v['arm'] in arms])
    groups={arms:group(arms) for arms in [*ARMS,'EF','GI','GHI','ABCDEF',ARMS]}
    return dict(rows=rows,groups=groups,pairs=pairs,collisions=possibilities(),
                models=FAMILIES,syntax=len(list((OUT/'errors').glob('*.json'))))


def check(write=False):
    data=verify()
    for name,obj in [('play',data),('scores',{k:v for k,v in data.items() if k!='rows'})]:
        path=OUT/(name+'.json')
        if write and not path.exists():
            save(path,obj)
        need(get(path)==obj,'file '+name)
    return data


if __name__=='__main__':
    data=check(sys.argv[1:]==['--write'])
    print('36 sessions. Syntax errors',data['syntax'])
    for k in ARMS:
        print(k,data['groups'][k])
        for a,v in data['rows'].items():
            if v['arm']==k:
                print(a,v['token'],v['text'],v['picked'])
    print(data['pairs'])
