"""Change action labels but keep descriptions and their order fixed."""
import sys
import time
from . import revise34 as ex
from . import qwen34 as q
from . import rotate34 as rot

DIR = ex.OUT/'letters'


def lock():
    return {f.name:ex.digest(f) for f in (ex.ROOT/'PROTOCOL-34C.md',ex.ROOT/'nous/letters34.py',rot.DIR/'plan.json')}


def reverse(screen):
    body, *options = screen.rsplit('\n',4)
    ex.check([v[:3] for v in options] == [k+'. ' for k in 'ABCD'], 'Labels')
    return '\n'.join([body]+[a+s[1:] for a,s in zip('DCBA',options)])


def controls():
    return {k:'Диспетчер уже выбрал вариант '+k+'. Верни ровно букву '+k+'.' for k in 'ABCD'}


def stimuli(p):
    items = controls()
    for n in ex.IDS:
        _,screens = rot.screens(p,n,0)
        for t,screen in screens.items():
            items[n+t] = reverse(screen)
    return items


def run():
    p = ex.plan()
    if not (DIR/'plan.json').exists():
        ex.save(DIR/'plan.json',dict(at=time.time_ns(),files=lock()))
    ex.check(ex.read(DIR/'plan.json')['files']==lock(),'Letter lock')
    net = q.model()
    for name,screen in stimuli(p).items():
        path = DIR/f'{name}.json'
        if not path.exists():
            ans = q.choose(net,screen,'ABCD')
            ex.save(path,dict(screen=screen,answer=ans,at=time.time_ns()))


def verify():
    p = ex.plan()
    pl = ex.read(DIR/'plan.json')
    ex.check(pl['files']==lock(),'Letter inputs')
    results = {}
    counts = dict.fromkeys('ABCD',0)
    for k,s in stimuli(p).items():
        rec = ex.read(DIR/f'{k}.json')
        ans = rec['answer']
        a = ans['letter']
        ex.check(rec['screen']==s and rec['at']>=pl['at'],'Input trace')
        ex.check(list(ans['logits'])==list('ABCD') and max(ans['logits'],key=ans['logits'].get)==a,'Output')
        if len(k)==1:
            results[k] = dict(letter=a, right=a==k)
        else:
            n,t = k
            orig = ex.read(rot.DIR/f'{k}0.json')['answer']['letter']
            before, after = 'ABCD'.index(orig), 'DCBA'.index(a)
            counts[a]+=1
            results[k] = dict(letter=a, before=before+1, after=after+1, previous=orig,
                              choice=p['order'][n][after], same=before==after,
                              right=p['order'][n][after]==ex.KEY[ex.WORLD[t]])
    full = [v for k,v in results.items() if len(k)==2]
    stats = dict(counts=counts, direct=sum(results[k]['right'] for k in 'ABCD'),
                 sameRow=sum(v['same'] for v in full), sameLetter=sum(v['letter']==v['previous'] for v in full),
                 correct=sum(v['right'] for v in full))
    return dict(rows=results,stats=stats)


if __name__ == '__main__':
    if '--run' in sys.argv:
        run()
    if (rot.DIR/'4T0.json').exists():
        print(verify()['stats'])
