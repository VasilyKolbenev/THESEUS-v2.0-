"""Separate sensitivity check for syntax accepted by the instructions but not by the frozen evaluator."""
import ast
from functools import lru_cache
from itertools import product
from random import Random
from . import rethink67 as b
from .life65 import sha,check,save,read
AUDIT=b.OUT/'audit.json'

class Adapt(ast.NodeTransformer):
    # max(0, e) -> e if e > 0 else 0, no other language extension.
    def visit_Call(self,t):
        self.generic_visit(t)
        if (isinstance(t.func,ast.Name) and t.func.id=='max' and len(t.args)==2 and not t.keywords
            and isinstance(t.args[0],ast.Constant) and t.args[0].value==0):
            zero,expr=t.args
            return ast.IfExp(ast.Compare(expr,[ast.Gt()],[zero]),expr,zero)
        return t

def alt(expr):
    try:
        tree=Adapt().visit(b.math.parse(expr))
        check(sum(1 for _ in ast.walk(tree))<=160,'extended complexity')
    except (SyntaxError,TypeError,ValueError,RecursionError):return lambda w:'?'*len(w)
    @lru_cache(maxsize=16384)
    def f(w):
        if not w:return ''
        try:v=b.math.predict(tree,list(map(int,w)))
        except (ArithmeticError,LookupError,TypeError,ValueError,RecursionError):v='?'
        return f(w[:-1])+v
    return f

def run(write=False):
    p=b.plan()
    z=read(b.STOP)
    check(z['plan']==sha(b.PLAN),'second plan')
    rng=Random(p['seed'])
    extra=[''.join(rng.choices('0123',k=rng.randint(10,18))) for _ in range(256)]
    results={}
    for k,row in z['scores'].items():
        past=b.ticket(k)[4]
        x,y=map(alt,row['rules'])
        w=row['word']
        def rate(words):
            n=cx=cy=both=need=got=0
            witness=None
            for t in words:
                if any(t in v for v in past):continue
                a,d=b.hw.pair(t,3)
                ok=x(t)==a
                ok2=y(t)==d
                n+=1
                cx+=ok
                cy+=ok2
                both+=ok and ok2
                if a!=d:
                    need+=1
                    got+=ok and ok2
                    if not (ok and ok2) and witness is None:witness=[t,[x(t),y(t)],[a,d]]
            return dict(n=n,x=cx,y=cy,both=both,need=need,got=got,witness=witness)
        pred=[x(w),y(w)]
        results[k]=dict(pred=pred,passed=bool(row['novel'] and pred==row['true'] and pred[0]!=pred[1]),
            short=rate((''.join(t) for t in product('0123',repeat=6))),long=rate(extra))
    payload=dict(parent=sha(b.STOP),source=sha(b.run.ROOT/'nous/audit67.py'),scores=results)
    if write:save(AUDIT,payload)
    check(payload==read(AUDIT),'syntax sensitivity')
    return payload
