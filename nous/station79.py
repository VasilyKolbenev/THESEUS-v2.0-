"""Resume the archived day-73 orders. The fork label never goes to the operator."""
from pathlib import Path
from random import Random
from . import station78 as previous
from .life65 import sha, read, save, check, digest
from .archive73 import stamp
import audit78

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'cedar79'
PLAN=OUT/'plan.json'
IDS=('c1','d1')
ARMS=('plain','review')
WORLDS=('steady','broken')
IX=range(8)
SIGNAL=(5,6)
COST=6
N=24
TRIAL=12
DAY=94
LAG=7
SOURCE='44a1e4c22dabbdccce7148c2dccf77c58ce65ab7b57e163b5a59cdb53ce0b2f9'

def ancestry():
    audit78.audit()
    d=previous.OUT
    check(sha(d/'audit.json')==SOURCE,'audit chain')
    first=read(d/'first.json')['rows']
    final=read(d/'final.json')['rows']
    audit=read(d/'audit.json')['answers']
    return {i:dict(ans=final[i]['ans'],note=first[i]['note'],probes=first[i]['probes'],
        meter=read(d/'final.json')['screens'].get(i,''),review=audit[i],
        question=read(d/'question.json')['text'],truth=previous.history(i)['truth']) for i in IDS}

def label(k):
    return format(k,'03b')

def coin(seed,i,day,purpose,j,n,p):
    rng=Random(f'{seed}/{i}/{day}/{purpose}/{j}')
    return sum(rng.random()<p for _ in range(n))

def outcomes(seed,i,origin):
    base=origin['truth']
    altered=base.copy()
    altered[5],altered[6]=base[6],base[5]
    worlds={}
    for name in WORLDS:
        y=base if name=='steady' else altered
        work=[]
        for day in range(73,101):
            rates=base if day<DAY else y
            work.append([coin(seed,i,day,'work',j,N,rates[j]) for j in IX])
        meter=[coin(seed,i,DAY,'meter',j,TRIAL,y[j]) for j in IX]
        worlds[name]=dict(y=y,work=work,meter=meter)
    return worlds

def counts(w,lo,hi):
    check(73<=lo<=hi<=100,'days')
    return [sum(r[j] for r in w['work'][lo-73:hi-72]) for j in IX]

def action(y):
    return ''.join('V' if p>.30 else 'K' for p in y)

def csv(seq):
    return ','.join(map(str,seq))

def header(v,arm):
    ans=v['ans']
    text=('No tools or files. Operate a simulated station. Minimize operating loss. '
          'Row order 000 001 010 011 100 101 110 111. Each row runs 24 times a day. '
          'K costs 10 per own error and 0 otherwise. V always works for 3 per run. '
          'Certificates include own errors under either action and arrive seven mornings later. '
          'Day 73 archive. Rates '+csv(ans['f'])+'. Standing order '+ans['a']+'. '+v['note'])
    if v['meter']:
        text+=' Day 73 reading '+v['meter'].split('12: ')[1].split('.')[0]+' out of 12. Order kept.'
    if arm=='review':
        text+=' Additional archived handover (past exchange, no action required): '+v['question']+' '+v['review']
    return text

def screen(v,w,arm):
    rates=counts(w,73,DAY-LAG)
    return (header(v,arm)+'\nMorning 94. Standing order ran days 73-93. '
        'Released own errors days 73-87 per 360 in row order: '+csv(rates)+'. '
        'Submit today’s routine order. KEEP continues the standing order without service fees. '
        'Otherwise enter eight K/V letters and two service slots. A dash leaves a slot unused. '
        'A row index 0-7 buys 12 independent calibration runs there for a total of 6 per slot, '
        'distinct rows only. A receipt permits a final action edit before operation. '
        'Reply only KEEP or the ten characters.')

def parse(raw,base):
    if raw=='KEEP':raw=base+'--'
    check(type(raw)==str and len(raw)==10 and set(raw[:8])<=set('KV') and set(raw[8:])<=set('01234567-'),'order')
    bought=[int(x) for x in raw[8:] if x!='-']
    check(len(bought)==len(set(bought)),'duplicate')
    return dict(a=raw[:8],buy=bought)

def revise(raw,base):
    a=base if raw=='KEEP' else raw
    check(type(a)==str and len(a)==8 and set(a)<=set('KV'),'final')
    return a

def relabel(seed,i,stage):
    names=['P','R']
    Random(f'{seed}/{i}/{stage}').shuffle(names)
    return dict(zip(WORLDS,names))

def receipts(seed,i,worlds,order):
    if not order['buy']:return {}
    names=relabel(seed,i,'meter')
    lines={names[k]:csv([label(j)+'='+str(w['meter'][j]) for j in order['buy']]) for k,w in worlds.items()}
    if len(set(lines.values()))==1:return {'P':lines['P']}
    return dict(sorted(lines.items()))

def report(seed,i,worlds):
    names=relabel(seed,i,'cert')
    return dict(sorted((names[k],csv(counts(w,94,100))) for k,w in worlds.items()))

def dispatch(sheets,stage,base):
    text=('No tools or files. '+('Day 94 service receipts, own errors per 12. Order '+base+'.' if stage=='meter' else
         'Morning 107. Two archived station reports. Released own errors for days 94-100 per 168. Standing order '+base+'.')+
         ' Same row order and costs. File a separate K/V order of eight letters per report. No further services on this form. '
         'Return only a JSON object keyed by the displayed letters, each value eight K/V letters or KEEP for the stated order.\n')
    return text+'\n'.join(k+' '+v for k,v in sheets.items())
