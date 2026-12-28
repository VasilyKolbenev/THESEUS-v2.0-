"""Audit of the optional evidence format, independent of the primary score."""
import sys
import re
from . import proof46 as b
from .judge46 import inspect as main_capture, source
from .kernel45 import delta
from .station46 import get,save,need,sha


def decode(raw,d,forms):
    tokens=raw.replace('−','-').split()
    if len(tokens)!=2:
        return '?','?'
    flags=[]
    for s in tokens:
        if re.fullmatch(r'[+-]?[0-9]{1,6}',s):
            flags.append(True)
        elif re.fullmatch('[1-4],[1-4]',s):
            flags.append(False)
        else:
            return '?','?'
    claim=str(sum(1<<j for j,x in enumerate(flags) if x))
    valid=all(b.verify(d,f,s) is flag for f,s,flag in zip(forms,tokens,flags))
    return claim,claim if valid else '?'


def counts(items):
    return {name:dict(hit=sum(i[k]==i['truth'] for i in items),skip=sum(i[k]=='?' for i in items),
                       wrong=sum(i[k] not in ('?',i['truth']) for i in items),
                       falseBoth=sum(i[k]=='3' and i['truth']=='0' for i in items))
            for name,k in [('direct','direct'),('claim','claim'),('checked','checked')]}

def inspect(write=False):
    a=main_capture()
    p=b.plan()
    table={}
    need(set(p['rows'])=={f.stem for f in (b.DIR/'raw').glob('*.json')},'inventory')
    for key,r in p['rows'].items():
        rec=get(b.file(key))
        need(rec==dict(at=rec['at'],screen=b.screen(r),text=rec['text'],lock=sha(b.PLAN))
             and rec['at']>p['at'],'invalid proof capture')
        table[r['scene'],r['kind'],r['method']]=dict(key=key,**rec)
    need(len(table)==30,'missing trial')
    items=[]
    for i,kind in b.product(range(3),b.TYPES):
        q=b.PROBES[i]
        forms=b.bands(i,kind)
        direct=table[i,kind,'direct']
        proof=table[i,kind,'proof']
        guess=direct['text'] if direct['text'] in ('1','2','3','0') else '?'
        claim,checked=decode(proof['text'],delta(q),forms)
        truth=source(q,forms)
        need(checked in ('?',truth),'unsound certificate')
        items.append(dict(scene=i,kind=kind,probe=[list(r) for r in q],forms=forms,truth=truth,
                          direct=guess,claim=claim,checked=checked,one=direct,two=proof))
    pairs=dict(win=sum(x['checked']==x['truth']!=x['direct'] for x in items),
               loss=sum(x['direct']==x['truth']!=x['checked'] for x in items))
    rejected=[x['key'] for x in a['rows'].values() if x['internal'] and x['first']!='?' and
              x['first']!=source(x['probe'],x['forms'])]
    res=dict(items=items,stats=counts(items),changes=pairs,rejected=rejected,
             bykind={k:counts([x for x in items if x['kind']==k]) for k in b.TYPES})
    f=b.DIR/'analysis.json'
    if write and not f.exists():
        save(f,res)
    need(get(f)==res,'analysis')
    return res


if __name__=='__main__':
    d=inspect(sys.argv[1:]==['--write'])
    print(d['stats'],d['changes'],d['rejected'])
    for x in d['items']:
        print(x['scene'],x['kind'],x['truth'],x['one']['text'],repr(x['two']['text']),x['claim'],x['checked'])
