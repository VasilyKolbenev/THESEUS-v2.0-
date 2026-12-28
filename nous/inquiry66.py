"""Adaptive front end. No environment, intervention key, source type or target input."""
from math import sqrt
from . import noetic5 as core

WINDOW=24
PRICE=.20
TOOLS=('skip','A0','B0','C0','A+','B+','C+')
# A symbol at index 0 always denotes the inherited rule. The other four are anonymous timing bins.
def prior(state):
    hist={a:[] for a in TOOLS}
    for record in state['diary']:
        if not record['alert']:continue
        obs=dict(rows=record['rows'],alert=record['alert'],order=list(range(len(record['rows']))),
                 base=2,read=[0]*(2*len(record['rows'])))
        judge=measure(state['model'],obs,record['cal'],record['miss'])
        hist['skip'].append([0,[judge(inherited(state['model'],obs))]])
    return {k:v[-WINDOW:] for k,v in hist.items()}

def inherited(model,p):
    return next(i for i,row in enumerate(p['rows']) if core.match(model['split'],row))

def project(model,p,who,ask):
    # Relabel only the routing column for the unmodified downstream controller.
    rows=list(p['rows'])
    old=inherited(model,p)
    x,y=rows[old],rows[who]
    rows[old]=x[:2]+y[2]+x[3:]
    rows[who]=y[:2]+x[2]+y[3:]
    return core.decide(model,dict(p,rows=rows),ask)

def measure(model,obs,cal,miss):
    memo={}
    def score(i):
        if i not in memo:
            out=project(model,obs,i,lambda k:cal[k//2][k%2])
            mistakes=sum((p>.5)!=bit for p,bit in zip(out['p'],sum(miss,[]),strict=True))
            memo[i]=mistakes+core.COST*len(out['checks'])
        return memo[i]
    return score

def fit(history):
    """Cost of a piecewise action rule, plus a bounded optimism bonus for little data."""
    result={}
    for tool,rows in history.items():
        by={}
        for effect,loss in rows:
            sums=by.setdefault(str(effect),[0.]*len(loss))
            for j,v in enumerate(loss):sums[j]+=v
        picks={k:values.index(min(values)) for k,values in by.items()}
        total=sum(min(values) for values in by.values())
        n=len(rows)
        expected=(total+.65)/(n+1)
        result[tool]=dict(n=n,expected=expected,rank=expected-.65/sqrt(n+1)+(0 if tool=='skip' else PRICE),
                          route=[picks.get(str(i),0) for i in range(4)])
    return result

def propose(state,obs):
    # This forecast and conditional routing plan are finalized before receiving any reply.
    scores=fit(state['inquiry'])
    pred=core.estimate(state['model'],obs['alert'],[core.match(state['model']['split'],s) for s in obs['rows']],[])[1]
    action=min(TOOLS,key=lambda a:scores[a]['rank']) if core.risk(pred)>0 else 'skip'
    shift=1+(state['age']+core.ALPHABET.index(obs['rows'][0][0]))%3 if action.endswith('+') else 0
    return dict(tool=action,shift=shift,expected=scores[action]['expected'],values=scores,
                routes=scores[action]['route'],initial=inherited(state['model'],obs))

def options(state,obs,tool):
    old=inherited(state['model'],obs)
    if tool=='skip':return [old]
    before=obs['timing'][tool[0]]
    return [old]+[before.index(i) for i in range(4)]

def route(state,obs,plan,reply):
    effect=0
    if reply is not None:
        before=obs['timing'][plan['tool'][0]]
        offsets={(v-u)%4 for u,v in zip(before,reply,strict=True)}
        if len(offsets)!=1:raise ValueError('inconsistent clock')
        effect=offsets.pop()
    candidates=options(state,obs,plan['tool'])
    if reply is None:return plan['initial'],0
    return candidates[plan['routes'][effect]],effect

def learn(state,obs,tool,effect,cal,miss):
    if not obs['alert']:return
    # Only the chosen button's response is known. A passive forecast can always be scored.
    judge=measure(state['model'],obs,cal,miss)
    for name in (['skip'] if tool=='skip' else ['skip',tool]):
        losses=[judge(who) for who in options(state,obs,name)]
        history=state['inquiry'][name]
        history.append([effect if name!='skip' else 0,losses])
        del history[:-WINDOW]
