"""Isolated local model block. No network. Reuses model files and integrity checks from 17."""
import sys
import time
from . import revise34 as ex

def model():
    # A staged experiment may use a read-only installation of the original lab.
    if not (ex.ROOT / 'nous/local17.py').exists():
        import nous
        nous.__path__.append(str(ex.ROOT.parents[2] / 'ProjectNous' / 'nous'))
    from .local17 import model as local
    return local()


def question(screen, allowed):
    return ('<|im_start|>system\nТы управляешь городом. Выбери одно действие. Ответь только буквой '
            + ', '.join(allowed) + '.<|im_end|>\n<|im_start|>user\n'
            + screen + ' /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')


def choose(net, screen, allowed):
    np = net.np
    token = {a: net.tok.encode(a).ids for a in allowed}
    ex.check(all(len(v)==1 for v in token.values()), 'Single token')
    ids = net.tok.encode(question(screen, allowed)).ids
    kv = [np.zeros((1,8,0,128),np.float32)] * 56
    for start in range(0,len(ids),160):
        section = ids[start:start+160]
        stop = start + len(section)
        data = dict(input_ids=np.array([section],np.int64),attention_mask=np.ones((1,stop),np.int64),
                    position_ids=np.arange(start,stop,dtype=np.int64)[None,:],**dict(zip(net.names,kv)))
        scores,*kv=net.net.run(None,data)
        logits={k:float(scores[0,-1,v[0]]) for k,v in token.items()}
        del scores
    ex.check(all(np.isfinite(v) for v in logits.values()), 'Nonfinite')
    return dict(logits=logits, letter=max(logits,key=logits.get), length=len(ids))


def trial(p, n, t, rep, lookup):
    checks, order = ex.layout(p,n,rep)
    s = ex.street(n,t)
    initial = s + '\n' + ex.inspect_menu(checks)
    first = lookup(initial,'AB')
    paid = checks['AB'.index(first['letter'])]
    update = ex.after(n,t,paid)
    second = s + '\n' + update + '\n' + ex.investments(n,order)
    final = lookup(second,'ABCD')
    choice = order['ABCD'.index(final['letter'])]
    return dict(n=n, t=t, rep=rep, initial=initial, first=first, update=update,
                second=second, final=final, result=ex.outcome(t,paid,choice))


def path(n,t,rep):
    return ex.OUT/f'local/{rep}/{n}{t}.json'


def run():
    p = ex.plan()
    net = model()
    start = time.monotonic()
    for rep in [0,1]:
        for n in ex.IDS:
            for t in ex.ALL:
                f = path(n,t,rep)
                if f.exists():
                    continue
                row = trial(p,n,t,rep,lambda s,k: choose(net,s,k))
                ex.save(f,dict(at=time.time_ns(),lock=ex.digest(ex.OUT/'plan.json'),**row))
            print('Block',rep,'city',n,'seconds',round(time.monotonic()-start,1),flush=True)


def verify():
    p = ex.plan()
    lock = ex.digest(ex.OUT/'plan.json')
    blocks = []
    for rep in (0,1):
        block = {}
        for n in ex.IDS:
            block[n] = {}
            for t in ex.ALL:
                rec = ex.read(path(n,t,rep))
                ex.check(rec.pop('at') >= p['at'] and rec.pop('lock') == lock, 'Time or lock')
                it = iter([rec['first'], rec['final']])
                def replay(screen, allowed):
                    r = next(it)
                    logits = r['logits']
                    ex.check(list(logits) == list(allowed) and max(logits,key=logits.get)==r['letter'], 'Scoring')
                    return r
                ex.check(trial(p,n,t,rep,replay)==rec, 'Replay')
                block[n][t]=rec['result']
            for t in 'RT':
                ex.check(ex.read(path(n,t,rep))['first']==ex.read(path(n,'R',rep))['first'], 'Matched input')
        blocks.append(dict(rows=block, stats=ex.aggregate(block)))
    return blocks


if __name__ == '__main__':
    if '--run' in sys.argv:
        run()
    print([b['stats'] for b in verify()])
