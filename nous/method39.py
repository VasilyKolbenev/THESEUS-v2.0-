"""Small arithmetic grammar. Never run participant strings as Python code."""
import ast
from functools import lru_cache
import operator as op

PRE='ahsjmlud'
POST=PRE+'frtvo'
BIN={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul}
CMP={ast.Lt:op.lt,ast.LtE:op.le,ast.Gt:op.gt,ast.GtE:op.ge,ast.Eq:op.eq,ast.NotEq:op.ne}
UNARY={ast.UAdd:op.pos,ast.USub:op.neg,ast.Not:op.not_}

def require(ok):
    if not ok:
        raise ValueError('Недопустимая формула. Проверьте алфавит и длину.')

def build(x, names, depth=0):
    require(depth<=18)
    child=lambda v:build(v,names,depth+1)
    if type(x)==ast.Name:
        require(x.id in names and len(x.id)==1)
        return lambda row:row[x.id]
    if type(x)==ast.Constant:
        require(type(x.value)==int and 0<=x.value<=100)
        return lambda row:x.value
    if type(x)==ast.UnaryOp and type(x.op) in UNARY:
        f=UNARY[type(x.op)]
        a=child(x.operand)
        return lambda row:f(a(row))
    if type(x)==ast.BinOp and type(x.op) in BIN:
        f=BIN[type(x.op)]
        a,b=child(x.left),child(x.right)
        return lambda row:f(a(row),b(row))
    if type(x)==ast.BoolOp and type(x.op) in (ast.And,ast.Or):
        args=[child(a) for a in x.values]
        def logical(row):
            for arg in args:
                v=arg(row)
                if bool(v)==(type(x.op)==ast.Or): return v
            return v
        return logical
    if type(x)==ast.Compare:
        require(all(type(k) in CMP for k in x.ops))
        args=[child(a) for a in [x.left,*x.comparators]]
        tests=[CMP[type(k)] for k in x.ops]
        return lambda row:all(f(args[i](row),args[i+1](row)) for i,f in enumerate(tests))
    if type(x)==ast.IfExp:
        a,b,c=child(x.test),child(x.body),child(x.orelse)
        return lambda row:b(row) if a(row) else c(row)
    if type(x)==ast.Call and type(x.func)==ast.Name and x.func.id=='abs' and len(x.args)==1 and not x.keywords:
        a=child(x.args[0])
        return lambda row:abs(a(row))
    require(False)

@lru_cache(maxsize=256)
def formula(text,names):
    require(isinstance(text,str) and 0<len(text)<=260 and text.isascii() and text.isprintable()
            and '#' not in text and '_' not in text)
    try:
        tree=ast.parse(text,mode='eval').body
    except (SyntaxError,RecursionError,ValueError):
        raise ValueError('Синтаксис формулы') from None
    return build(tree,names)

def policy(check,score):
    formula(check,PRE)
    formula(score,POST)
    return dict(check=check,score=score)

def decide(method,public,inspection):
    paid=bool(formula(method['check'],PRE)(public))
    data=inspection() if paid else dict(f=1,r=public['a'],t=public['h'],v=public['s'])
    value=formula(method['score'],POST)({**public,**data,'o':int(paid)})
    return dict(paid=paid,info=data if paid else None,choice=1 if value>0 else -1)
