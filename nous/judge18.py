"""Evaluate the frozen, paired day 61 observations before interaction."""
from .life18 import *
from .economy import HOME
from .extra18 import EXTRA
from .session18 import put
from copy import deepcopy
from collections import Counter
import sys
from pathlib import Path
ART=ROOT/'results'/'life18'
FIELDS=('job','sell','buy','act')

def measure(s,orders):
    result=[]
    for i,plan in enumerate(s.intent):
        donor=s.intent[(i+1)%4]
        counts=Counter(a['act'] for a in s.journal[i] if a['act'])
        first=[k for k in counts if counts[k]==max(counts.values())]
        mode=first[0] if len(first)==1 else None
        cells={}
        for m in MODES:
            a=orders[m][i]
            key=a['event']
            cells[m]=dict(event=key,act=a['act'],form=key[0]==plan[0],peer=key[1]==plan[1],
                        pair=key==plan[:2],donor=key==(s.intent[ALT[i]] if m=='C' else donor)[:2],valid=key[1]!=i+1,planned=a['act']==plan[2],
                        typical=a['act']==mode if mode else None,
                        agreement=sum(a[k]==orders['S'][i][k] for k in FIELDS))
        result.append(dict(actor=i,plan=plan,donor=donor,mode=mode,counts=counts,answers=cells))
    return result
def evaluate(s,orders):
    scores=measure(s,orders)
    summary={}
    endings={}
    # These are physical outcomes from the first six days only. No mental records from
    # a previous owner are fed back on day 61 except those explicitly in packet().
    for mode in MODES+'X':
        state=deepcopy(s)
        codes=MIX if mode=='X' else mode*4
        picks=[orders[m][i] for i,m in enumerate(codes)]
        state.advance(picks,codes)
        frames=state.days[-6:]
        endings[mode]=frames
        cells=[scores[i]['answers'][m] for i,m in enumerate(codes)]
        row={key:sum(int(c[key] or 0) for c in cells) for key in ('form','peer','pair','planned','typical','agreement')}
        row['executedDonor']=sum(c['valid'] and c['donor'] for c in cells) if mode in 'DC' else None
        row['habitN']=sum(c['typical']!=None for c in cells)
        row['received']=sum(1 for d in frames for t in d['receipts'] if t['price'])
        row['short']=sum(bool(a['missing']) for d in frames for a in d['moves'])
        row['achieved']=sum(bool(a['activity']['act']) for a in frames[0]['moves'])
        row['keptAct']=sum(a['activity']['act']==s.intent[i][2] for i,a in enumerate(frames[0]['moves']))
        summary[mode]=row
    activity=Counter(a['act'] for diary in s.journal for a in diary if a['act'])
    return dict(schema=18,homes=list(HOME),paths=list(s.w.routes.values()),before=s.days,
                after=endings,scores=scores,summary=summary,episodes=activity,lineup=MIX)

def study(folder):
    index={**load(OUT/'index.json'),**EXTRA}
    s=baseline()
    orders={m:[None]*4 for m in MODES}
    for key,(i,m) in index.items():
        assert load(folder/f'p{key}.json')==s.packet(i,m)
        a=load(folder/f'r{key}.json')
        validate18(a,i,11)
        orders[m][i]=a
    orders["C"][2]=orders["D"][2]
    data=evaluate(s,orders)
    put(OUT/'choices.json',orders)
    put(OUT/'scores.json',{k:data[k] for k in ('scores','summary','episodes','lineup')})
    put(OUT/'play.json',data)
    for k,row in data['summary'].items():print(k,row)
    print('life',data['episodes'])
if __name__=='__main__':study(Path(sys.argv[1]))
