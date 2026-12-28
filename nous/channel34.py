"""One pre-specified change to the system instruction. Reuse the identical inference function."""
import sys
import time
from types import FunctionType
from . import revise34 as ex
from . import qwen34 as q
from . import rotate34 as rot
from . import letters34 as labels

DIR = ex.OUT/'channel'


def neutral(screen,allowed):
    src = q.question(screen,allowed)
    old = 'Ответь только буквой ' + ', '.join(allowed) + '.'
    ex.check(old in src,'Missing list')
    return src.replace(old,'Ответь только буквой.',1)


def ready(answers, allowed):
    return set(answers)==set(allowed) and all(answers[k]==k for k in allowed)


def stimuli():
    for style in ('listed','neutral'):
        for options in ('AB','ABCD'):
            for k in options:
                yield style+options+k,style,options,labels.controls()[k]
    p = ex.plan()
    for n in ex.IDS:
        _,screens=rot.screens(p,n,0)
        for t,screen in screens.items():
            yield n+t,'neutral','ABCD',screen


def markers():
    return {f.name:ex.digest(f) for f in (ex.ROOT/'PROTOCOL-34E.md',ex.ROOT/'nous/channel34.py',
                                         rot.DIR/'plan.json', labels.DIR/'plan.json')}


def run():
    if not (DIR/'plan.json').exists():
        ex.save(DIR/'plan.json',dict(at=time.time_ns(),files=markers()))
    ex.check(ex.read(DIR/'plan.json')['files']==markers(),'Channel inputs')
    # Bind the same compiled scorer to a private prompt function, keeping the locked run untouched.
    unlisted = FunctionType(q.choose.__code__,dict(q.choose.__globals__,question=neutral))
    net=q.model()
    for key,style,options,screen in stimuli():
        path = DIR/(key+'.json')
        if not path.exists():
            ans = (unlisted if style=='neutral' else q.choose)(net,screen,options)
            ex.save(path,dict(at=time.time_ns(),style=style,screen=screen,allowed=options,answer=ans))


def verify():
    p=ex.plan()
    pl=ex.read(DIR/'plan.json')
    ex.check(pl['files']==markers(),'Channel lock')
    ab = {k:{v:{} for v in ['AB','ABCD']} for k in ['listed','neutral']}
    long = {n:{} for n in ex.IDS}
    for key,style,options,screen in stimuli():
        row=ex.read(DIR/(key+'.json'))
        ans=row['answer']
        ex.check(row['at']>=pl['at'] and row['style']==style and row['allowed']==options and row['screen']==screen,'Channel prompt')
        ex.check(list(ans['logits'])==list(options) and max(ans['logits'],key=ans['logits'].get)==ans['letter'],'Channel choice')
        if len(key)>2:
            ab[style][options][key[-1]]=ans['letter']
        else:
            n,t=key
            long[n][t]=p['order'][n][options.index(ans['letter'])]
    tests={k:{v:dict(passed=ready(o,v),correct=sum(a==b for a,b in o.items()),answers=o)
              for v,o in groups.items()} for k,groups in ab.items()}
    stats=dict(changed=sum(v['R']!=v['T'] for v in long.values()),
               both=sum(v['R']=='old' and v['T']=='move' for v in long.values()),
               correct=sum((v['R']=='old')+(v['T']=='move') for v in long.values()))
    return dict(preflight=tests,rows=long,stats=stats)


if __name__ == '__main__':
    if '--run' in sys.argv:
        run()
    print(verify())
