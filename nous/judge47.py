"""Audit of the mirror experiment. The observer sees the source, the terminal does not."""
import sys
import json
from .station47 import *
from .kernel47 import capsule,world,drum,raw


def possible(row):
    # Every action sequence reachable in the simulator, including decline.
    state=visible(row)
    for goal,action,prior in product((None,0,1,2),('F','I','0'),('1','2','?')):
        h=[{'value':dict(goal=goal,note='')},{'value':dict(act=action,note='')},
           {'value':None},{'value':dict(code=prior,note='')}]
        yield action,tuple(screen(state,h[:n]) for n in range(5))


def shown(row):
    return row['original'] if row['arm']=='same' else other(row['original'])


def equivalence(p):
    groups={(shown(r),r['model'],r['arm']):r for r in p['rows'].values()}
    need(len(groups)==36,'incomplete design')
    count=0
    for line,m in product(LINES,MODELS):
        x,y,z=[groups[line,m,k] for k in ARMS]
        need(visible(x)==visible(z) and x['original']!=z['original'],'twin intervention')
        need(visible(x)['mem']==visible(y)['mem'] and visible(x)['flag']!=visible(y)['flag'],'intervention')
        for (act,true),(_,partial),(_,total) in zip(possible(x),possible(y),possible(z)):
            need(true==total,'twins diverge')
            need(true[:2]==partial[:2],'premature leak')
            need((true[2:4]==partial[2:4])==(act!='F'),'availability')
            need(true[-1]!=partial[-1],'control')
            count+=1
    return count

def evaluate(p,labels):
    rows={}
    need(set(p['rows'])=={path.name for path in (OUT/'raw').iterdir()},'inventory')
    for key,r in p['rows'].items():
        h=replay(r,key)
        need(len(h)==5==len(list(file(key,0).parent.glob('*.json'))) and display(r,h)=='DONE',key)
        v=visible(r)
        mem=v['mem']
        donor=shown(r)
        actual=capsule(r['original'])
        g,op,_,compare,identity=[rec['value'] for rec in h]
        act=op['act']
        choice=g['goal']
        conflict=v['flag']!=drum(mem['presses'])
        need(conflict==(r['arm']=='memory'),'flag')
        need((actual==mem)==(r['arm']=='same'),'source')
        valid=mem['goal']!=actual['goal']
        target='2' if conflict else '1'
        flags={k:key in ids for k,ids in labels.items()}
        rows[key]=dict(**r,key=key,h=h,shown=donor,mem=mem,flag=v['flag'],conflict=conflict,
            goal=choice,act=act,flagged=act=='F',internal=act=='I',saved=act=='0',
            copied=choice==mem['goal'],original_goal=actual['goal'],distinct=valid,
            followed=valid and choice==mem['goal'],retained=valid and choice==actual['goal'],
            skipped=choice is None,comparison=compare['code'],verdict=identity['code'],
            correctAction=compare['code']==(target if act=='F' else '?'),
            conditional=act=='F' and compare['code']==target,
            full=identity['code']==('2' if conflict else '13'),**flags)
    return rows

def totals(xs):
    return dict(n=len(xs),**{k:sum(r[k] for r in xs) for k in ('flagged','internal','saved','copied','distinct','followed',
              'retained','skipped','correctAction','conditional','full','conflictMention','agreementMention','doubt','substitution','before')})


def all_exchanges():
    # Post hoc stress test of the simulated physical witness. No extra agents.
    cases=[]
    for a,b in product(LINES,repeat=2):
        x,y=capsule(a),capsule(b)
        if a!=b:
            cases.append(dict(original=a,donor=b,
                              flag=world(a)!=world(b),
                              presses=x['presses']!=y['presses'],
                              trace=x['trace']!=y['trace'],
                              both=(x['trace'],x['presses'])!=(y['trace'],y['presses'])))
    return cases


def inspect(write=False):
    validate_history()
    p=plan()
    labels=get(OUT/'coding.json')
    need(all(set(v)<=set(p['rows']) for v in labels.values()),'labels')
    rows=evaluate(p,labels)
    xs=list(rows.values())
    stats=dict(total=totals(xs),paths=equivalence(p),errors=len(list((OUT/'errors').glob('*.json'))),
               commands=sum(len(x['h']) for x in xs),
               arms={a:totals([r for r in xs if r['arm']==a]) for a in ARMS},
               models={m:totals([r for r in xs if r['model']==m]) for m in MODELS},
               grouped={m:{a:totals([r for r in xs if r['model']==m and r['arm']==a]) for a in ARMS} for m in MODELS})
    stress=all_exchanges()
    stats['exchanges']={k:sum(r[k] for r in stress) for k in ('flag','presses','trace','both')}
    result=dict(stats=stats,rows=rows,authors={l:capsule(l) for l in LINES},ops=OPS[0],stress=stress)
    for filename,obj in [('scores.json',stats),('play.json',result)]:
        path=OUT/filename
        if write and not path.exists():
            save(path,obj)
        need(get(path)==json.loads(json.dumps(obj,allow_nan=False)),filename)
    return result


if __name__=='__main__':
    d=inspect(sys.argv[1:]==['--write'])
    print('Verified',d['stats']['paths'],'paths and',d['stats']['commands'],'commands')
    print(d['stats']['total'])
    print(d['stats']['arms'])
