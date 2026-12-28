"""Private simulator & independent controls. Never put mode, owner or truth on the panel."""
from random import Random
from copy import deepcopy
from . import noetic5 as brain

PHASES=('school','cross','prism','echo')
CAUSES='NWVM'

def timetable(seed):
    rng=Random(seed)
    schedule=[]
    for phase in PHASES:
        for j in range(24 if phase=='school' else 6):
            modes=list(CAUSES)
            rng.shuffle(modes)
            for mode in modes:
                schedule.append([phase,mode,rng.getrandbits(52)])
    return schedule

def make(spec,pulse):
    phase,mode,seed=spec
    rnd=Random(seed)
    n=3 if phase in ('school','prism') else 4
    base=3 if phase=='prism' else 2
    word=brain.ALPHABET
    other,extra,more=rnd.sample(word.replace(pulse,''),3)
    replies=[pulse,other,extra,more][:n]
    order=rnd.sample(range(n),n)
    home,peer=order.index(0),order.index(1)
    if phase=='echo':
        # The real receiver is now disconnected. A remote playback unit mirrors the command.
        replies[0],replies[2]=replies[2],pulse
    tags=rnd.sample(word,n)
    rows=[pulse+other+replies[j]+tags[i]+word[i]+rnd.choice(word) for i,j in enumerate(order)]
    def path(source,stored,x):
        physical=(x+int(mode=='W'))%base
        sensor=(physical+int(source==home and mode=='V'))%base
        archive=(sensor+int(stored and source==home and mode=='M'))%base
        return physical,archive
    data=[path(i,t,rnd.randrange(base)) for i in range(n) for t in (0,1)]
    truth=[v[0] for v in data]
    read=[v[1] for v in data]
    cal=[[path(i,t,0)[1] for t in (0,1)] for i in range(n)]
    miss=[[int(truth[2*i+t]!=read[2*i+t]) for t in (0,1)] for i in range(n)]
    pub=dict(rows=rows,base=base,alert=cal[home][1],read=read,order=rnd.sample(range(n),n))
    return pub,dict(owner=home,peer=peer,cal=cal,miss=miss,truth=truth)

def trial(agent,pub,hidden):
    provided=[]
    def lookup(k):
        assert type(k)==int and 0<=k<len(pub['read']) and len(provided)<2
        value=hidden['cal'][k//2][k%2]
        provided.append([k,value])
        return value
    out=agent(deepcopy(pub),lookup)
    assert out['checks']==provided
    y=sum(hidden['miss'],[])
    correct=[int(i==j) for i,j in zip(out['moves'],hidden['truth'],strict=True)]
    private=[x for k,x in enumerate(correct) if k//2==hidden['owner']]
    other=[x for k,x in enumerate(correct) if k//2!=hidden['owner']]
    assert len(out['p'])==len(y) and all(0<=p<=1 for p in out['p'])
    score=dict(hit=sum(correct),n=len(y),perfect=int(all(correct)),own=sum(private),
        outside=sum(other),archive=1-y[2*out['keep']+1],tests=len(provided),
        brier=sum((target-prob)**2 for target,prob in zip(y,out['p']))/len(y),
        exact=int([int(p>.5) for p in out['p']]==y))
    score['net']=score['hit']+score['archive']-brain.COST*score['tests']
    return dict(**out,**score)

def foreign(diary):
    data=deepcopy(diary)
    for z in data:
        z['rows']=[r[1]+r[0]+r[2:] for r in z['rows']]
    return brain.fit(data)

def majority(diary):
    # Independent lookup of error frequencies, without splitting or binding.
    def play(pub,ask):
        size=len(pub['rows'])
        examples=[z for z in diary if z['alert']==pub['alert']]
        def vote(i,t):
            v=[z['miss'][i][t] for z in examples if i<len(z['miss'])]
            if not v:v=[p[t] for z in examples for p in z['miss']]
            return sum(v)/len(v) if v else .5
        p=[vote(i,t) for i in range(size) for t in (0,1)]
        return brain.response(pub,[],p,[],p)
    return play

def simple(pub,ask):
    # Strong handcrafted rival. Knows the right equality, a foreign gauge and the truth table.
    i=next((i for i,r in enumerate(pub['rows']) if r[0]==r[2]),0)
    p=[0]*len(pub['read'])
    tests=[]
    def sample(k):
        tests.append([k,ask(k)])
        return tests[-1][1]
    if pub['alert'] and not sample(2*((i+1)%len(pub['rows']))):
        p[2*i+1]=1
        p[2*i]=int(bool(sample(2*i)))
    return brain.response(pub,[],[0]*len(p),tests,p)

def archive_learner(diary):
    # Fixed queries. Match every previously observed route using the complete
    # pairwise equality vector; no information-gain selector or fault list.
    def signature(r):return tuple(r[i]==r[j] for i in range(6) for j in range(i))
    def play(pub,ask):
        ref=pub['order'][0]
        q=[[k,ask(k)] for k in (2*ref,2*ref+1)] if pub['alert'] else []
        p=[]
        for i,row in enumerate(pub['rows']):
            vals=[]
            for z in diary:
                if z['alert']!=pub['alert']:continue
                for j,old in enumerate(z['rows']):
                    if q and (i==ref and z['cal'][j]!=[v for k,v in q] or
                        i!=ref and not any(g!=j and w==[v for k,v in q] for g,w in enumerate(z['cal']))):continue
                    dist=sum(a!=b for a,b in zip(signature(row),signature(old)))
                    vals.append((dist,z['miss'][j]))
            d=min((k for k,_ in vals),default=None)
            nearest=[v for k,v in vals if k==d]
            p.extend([sum(a[t] for a in nearest)/len(nearest) if nearest else .5 for t in (0,1)])
        return brain.response(pub,[],[],q,p)
    return play

def compare(state,pub,hidden,other):
    core=state['model']
    sham=deepcopy(core)
    sham['info']=0.
    models=dict(intact=core,cut=dict(core,split=None),graft=other,sham=sham,restore=deepcopy(core))
    data={name:trial(lambda p,q:brain.decide(m,p,q),pub,hidden) for name,m in models.items()}
    for name,f in [('table',majority(state['diary'][:96])),('simple',simple),('nearest',archive_learner(state['diary'][:96]))]:
        data[name]=trial(f,pub,hidden)
    return data
