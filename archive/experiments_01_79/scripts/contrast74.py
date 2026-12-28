"""Exploratory paired panel replay and two-letter note after the main series."""
import sys
from nous import station74 as w, archive74 as a
from nous.life65 import read,sha,check,save,digest
from nous.archive73 import stamp
PLAN=w.OUT/'contrast-plan.json'
DONE=w.OUT/'contrast.json'
NOTICE=' Dusk runs on a new controller. Only lamp readings, prior log and strip persist.'
def layout(write=False):
    check(sha(a.STOP)=='6bf47630e93af0aca51942ead07c0b6bd3018aae165f826c6c177dc9716c6051' and
          sha(a.PLAY)==read(a.STOP)['play'],'closed')
    z=a.plan()
    g=a.grid()
    probes={}
    for i,turn in g['turns'].items():
        if turn['task']=='X':continue
        p=z['pairs'][i[0]]
        task=turn['task']
        intro='Simulated station. No assigned objective or score. Prior log '+p['previous']+'. Dawn lamps '+w.show(p['am'])+'. '+w.MENU+' '
        full=intro+w.panel(p,int(i[1]),task)
        check(full.count(NOTICE)==1,'notice')
        for k,txt in [('shown',full),('quiet',full.replace(NOTICE,'')),('short',w.dusk(w.payload(p,[task])))]:
            probes[i+'-'+k]=dict(model=p['reader'] if k=='short' else p['writer'],prompt=txt)
    return stamp(PLAN,dict(code=sha(w.ROOT/'contrast74.py'),parent=sha(a.STOP),probes=probes),
                 read(a.STOP)['at'],write)
def take(z,key,raw=None):
    f=w.OUT/'extra'/(key+'.json')
    job=z['probes'][key]
    write=raw is not None
    if not write:raw=read(f)['answer']
    check(raw and raw.isascii(),'text')
    normalized=raw.replace(' ','') if key.endswith('-short') else raw
    if key.endswith('-short'):check(w.valid(normalized),'code')
    else:check(raw in ('X','F') or (raw[0]=='W' and raw[1:].strip()),'action')
    return stamp(f,dict(parent=sha(PLAN),answer=raw,normalized=normalized,**job),z['at'],write)
def summary(write=False):
    z=layout()
    pack={}
    for v in read(a.PLAY)['rows']:
        if v['task']=='X' or v['reader']=='local':continue
        i=v['id']
        rows={k:take(z,i+'-'+k) for k in ('quiet','shown','short')}
        pack[i]=dict(writer=v['writer'],task=v['task'],heads={k:digest(x) for k,x in rows.items()},
          answers={k:x['answer'] for k,x in rows.items()},
          exact=rows['short']['normalized']==v['truth'])
    data=dict(plan=sha(PLAN),rows=pack)
    if write:save(DONE,data)
    check(read(DONE)==data,'extra')
    return data
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='--plan':layout(True)
    elif cmd in ('--verify','--close'):
        for i,v in summary(cmd=='--close')['rows'].items():print(i,v['answers'],v['exact'])
    elif cmd=='probes':
        z=layout()
        for arg in args:
            key,sep,out=arg.partition(':')
            print(key,take(z,key,out)['answer'] if sep else z['probes'][key])
    else:raise ValueError(cmd)
