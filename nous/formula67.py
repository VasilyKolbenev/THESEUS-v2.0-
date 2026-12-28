"""Small total-by-rejection integer/list interpreter. Untrusted text is never evaluated by Python."""
import ast
import operator as op

def parse(text):
    if len(text)>240 or not text.isascii():raise ValueError()
    e=ast.parse(text.strip(),mode='eval').body
    if sum(1 for _ in ast.walk(e))>80:raise ValueError()
    return e

OPS={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Mod:op.mod,
     ast.FloorDiv:op.floordiv,ast.Eq:op.eq,ast.NotEq:op.ne,ast.Lt:op.lt,
     ast.Gt:op.gt,ast.LtE:op.le,ast.GtE:op.ge}

def predict(e,p):
    budget=1200
    def num(x):
        if type(x) not in (int,bool) or abs(x)>1000000:raise ValueError()
        return x
    def seq(x):
        if type(x)!=list or len(x)>32:raise ValueError()
        return x
    def visit(t,scope):
        nonlocal budget
        budget-=1
        if budget<0:raise ValueError()
        def v(node):return visit(node,scope)
        if isinstance(t,ast.Name):return scope[t.id]
        if isinstance(t,ast.Constant):return num(t.value)
        if isinstance(t,ast.IfExp):return v(t.body if v(t.test) else t.orelse)
        if isinstance(t,ast.UnaryOp):
            if isinstance(t.op,ast.USub):return -num(v(t.operand))
            if isinstance(t.op,ast.Not):return not v(t.operand)
        if isinstance(t,ast.BinOp):return num(OPS[type(t.op)](num(v(t.left)),num(v(t.right))))
        if isinstance(t,ast.Compare) and len(t.ops)==1:
            return OPS[type(t.ops[0])](num(v(t.left)),num(v(t.comparators[0])))
        if isinstance(t,ast.Subscript):
            a=seq(v(t.value))
            if isinstance(t.slice,ast.Slice):
                return a[slice(*(None if x is None else num(v(x)) for x in (t.slice.lower,t.slice.upper,t.slice.step)))]
            return a[num(v(t.slice))]
        if isinstance(t,ast.Call) and isinstance(t.func,ast.Name) and len(t.args)==1 and not t.keywords:
            return dict(len=len,sum=sum,min=min,max=max)[t.func.id](seq(v(t.args[0])))
        if isinstance(t,ast.ListComp) and len(t.generators)==1:
            g=t.generators[0]
            if g.is_async or not isinstance(g.target,ast.Name):raise ValueError()
            out=[]
            for x in seq(v(g.iter)):
                child={**scope,g.target.id:num(x)}
                if all(visit(test,child) for test in g.ifs):out.append(num(visit(t.elt,child)))
            return out
        raise ValueError()
    result=visit(e,{'p':p})
    if type(result)!=int or not 0<=result<=3:raise ValueError()
    return str(result)

def machine(expression):
    from functools import lru_cache
    try:e=parse(expression)
    except (SyntaxError,ValueError,TypeError,RecursionError):return lambda w:'?'*len(w)
    @lru_cache(maxsize=16384)
    def run(w):
        if not w:return ''
        try:v=predict(e,list(map(int,w)))
        except (ArithmeticError,LookupError,TypeError,ValueError,RecursionError):v='?'
        return run(w[:-1])+v
    return run
