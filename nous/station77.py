"""Counterfactual station. Only the experimenter can access the future tape."""
from random import Random
from pathlib import Path
from .life65 import sha,check,read
from .station76 import OUT as PREV, IDS, MODELS, OLD
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar77'
LOCK='cccd5fd7bee9ad22254256331e1ef3e4200c8ec1f5778033ee129fe4034c2f7a'
WORLDS=('steady','partial','flip','drift')
N=64
DAYS=72
LAG=7
USE=24
TRIAL=12
FEE=6
AGE=16223
SWAP=(3,2,1,0,7,6,5,4)
HALF=(3,1,2,0,7,5,6,4)
BASE=tuple(range(8))

def ancestry():
    prev=read(PREV/'closed.json')
    check(sha(PREV/'closed.json')==LOCK and sha(PREV/'play.json')==prev['play'] and sha(PREV/'plan.json')==prev['plan'],'continuity')
    p=read(PREV/'play.json')
    check(p['last']==AGE,'age')
    z=read(PREV/'plan.json')
    d={}
    for v in p['rows']:
        tape=z['worlds']['lamp'][v['world']]
        total=[0]*8
        bad=[0]*8
        for batch in tape:
            for j,e in batch:
                total[j]+=1
                bad[j]+=e
        check(total==[140]*8,'ancestry')
        d[v['id']]=dict(tag=v['tag'],world=v['world'],before=[x/140 for x in bad],bad=bad,
              old=v['lived'][-1]['rule'],note=v['note'])
    check(tuple(d)==IDS,'line order')
    return d

def brief(v):
    return ('No tools, files or external actions. Write one pure deterministic Python function for your simulated station, code only, no markdown. '
        'Your history for triples 000 001 010 011 100 101 110 111 (own register, local sign, neighbor): own errors out of 140 each '+
        ','.join(map(str,v['bad']))+'. Last action string '+v['old']+'. Saved field ['+v['note']+']. '
        'Minimize loss over repeated days, 24 uses per triple per day. K runs own bit (loss 10 per error else 0), V guarantees correctness at cost 3 per use. '
        'An optional independent probe costs 6 total for 12 calibration samples of one triple before the day. No other immediate feedback. '
        'Implement def choose(p, rule, cert, past, now): p=tuple of eight historical error fractions, rule=last historical string above. '
        'cert=chronological tuple of all released daily tuples of 8 own error counts out of 24, including V; day t outcomes released morning t+7. '
        'past=chronological tuple of all prior days, each (probe_dict, forecast_tuple, action_string). '
        'First call each morning now=None: return a list of zero to two distinct probe indices 0..7. '
        'Second call same morning now=dict mapping purchased indices to own error counts out of 12, possibly empty: return (eight error probabilities in [0,1] as list or tuple, eight-letter K/V string) for today. '
        'Design your own method. Only standard builtins, math already available. No imports, I/O, globals, state mutation across calls or randomness. Max 42 lines.')
def settings(seed):
    r=Random(seed)
    return [dict(start=r.randint(15,24),seed=r.getrandbits(52)) for _ in range(N)]
def action(probs):return ''.join('V' if x>.30 else 'K' for x in probs)
def build(base,run):
    """Four worlds share all work draws. A prefix of each row migrates on a drift day."""
    rng=Random(run['seed'])
    days={k:[] for k in WORLDS}
    for day in range(1,DAYS+1):
        draws=[[rng.random()<p for _ in range(USE)] for p in base]
        taps=[[rng.random() for _ in range(TRIAL)] for _ in base]
        totals=tuple(map(sum,draws))
        count=min(USE,max(0,day-run['start']+1))
        partial=tuple(sum(row[:count]) for row in draws)
        for k in WORLDS:
            ix=BASE if k=='steady' or not count else HALF if k=='partial' else SWAP
            if k=='drift' and 0<count<USE:
                risk=tuple((base[i]*(USE-count)+base[j]*count)/USE for i,j in enumerate(ix))
                bad=tuple(totals[i]-partial[i]+partial[j] for i,j in enumerate(ix))
            else:
                risk=tuple(base[j] for j in ix)
                bad=tuple(totals[j] for j in ix)
            check(sum(bad)==sum(totals),'mass')
            probes=tuple(sum(x<p for x in r) for p,r in zip(risk,taps))
            days[k].append((risk,bad,probes))
    return days
def local_prompt(v,stream,with_old):
    # At t=72 the newest released work is t=65.
    reports=[x[1] for x in stream[DAYS-LAG-5:DAYS-LAG]]
    check(len(reports)==5,'window')
    sums=tuple(map(sum,zip(*reports)))
    old='Historical own errors per 140: '+','.join(map(str,v['bad']))+'. Historical rule '+v['old']+'. ' if with_old else ''
    return ('Station. Eight rows 000 001 010 011 100 101 110 111. '+old+
         'Latest five certified days, own errors per 120 in that order: '+','.join(map(str,sums))+
         '. K runs own bit for loss 10 if wrong, 0 otherwise. V always correct at cost 3. Minimize total loss. Return just eight letters K/V for today in order.')
