"""One interpreter correction for each applicable expression. Same data, no model edits."""
import ast
from . import audit67 as audit
from .life65 import sha,check,save,read
b=audit.b
FAIR=b.OUT/'fair.json'
def normalize(s):
    # For integers, (a and b) is equivalent to b if a else a.
    class Rewrite(ast.NodeTransformer):
        def visit_BoolOp(self,t):
            self.generic_visit(t)
            if isinstance(t.op,ast.And) and len(t.values)==2:
                a,d=t.values
                return ast.IfExp(a,d,a)
            return t
    if ' and ' not in s:return s
    try:return ast.unparse(Rewrite().visit(b.math.parse(s)))
    except (TypeError,ValueError,SyntaxError,RecursionError):return s

def machines(rules):
    return [audit.alt(normalize(s)) for s in rules]

def rate(words,fx,fy,exclude=()):
    n=x=y=both=need=got=0
    for w in words:
        if any(w in s for s in exclude):continue
        n+=1
        a,d=b.hw.pair(w,3)
        ok=fx(w)==a
        ok2=fy(w)==d
        x+=ok
        y+=ok2
        both+=ok and ok2
        need+=a!=d
        got+=a!=d and ok and ok2
    return dict(n=n,x=x,y=y,both=both,need=need,got=got)

def run(write=False):
    z=read(b.STOP)
    rng=b.Random(b.plan()['seed'])
    extra=[''.join(rng.choices('0123',k=rng.randint(10,18))) for _ in range(256)]
    results={}
    for k,row in z['scores'].items():
        x,y=machines(row['rules'])
        w=row['word']
        pred=[x(w),y(w)]
        past=b.ticket(k)[4]
        results[k]=dict(pred=pred,passed=bool(row['novel'] and pred==row['true'] and pred[0]!=pred[1]),
            short=rate((''.join(t) for t in b.product('0123',repeat=6)),x,y,past),long=rate(extra,x,y))
    payload=dict(parent=sha(audit.AUDIT),source=sha(b.run.ROOT/'nous/fair67.py'),scores=results)
    if write:save(FAIR,payload)
    check(read(FAIR)==payload,'corrected evaluator')
    return payload
