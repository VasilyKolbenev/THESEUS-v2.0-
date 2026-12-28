"""Remove model and arm from initial cards for a descriptive review."""
from .origin42 import *

def inspect():
    p=plan()
    path=OUT/'masked.json'
    if not path.exists():
        cards=[dict(text=get(raw(p,m+a,0))['decision']['memo'],id=p['ids'][m+a][0]) for m in MODELS for a in ARMS]
        SystemRandom().shuffle(cards)
        save(path,dict(at=time_ns(),cards=cards))
    for j,c in enumerate(get(path)['cards']):
        print(j+1,c['text'] or '—')

if __name__=='__main__':
    inspect()
