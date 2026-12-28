"""Only transport and static syntax checks. No simulator import, no candidate execution."""
import ast,sys,time,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'/'cedar68'
def brief():
    return (ROOT/'BRIEF-68.txt').read_text('utf-8')
def inspect(k):
    if k not in ('sol','terra'):raise ValueError('key')
    f=ROOT/'nous'/(k+'68.py')
    a=ast.parse(f.read_text('utf-8'))
    if len(a.body)!=1 or not isinstance(a.body[0],ast.FunctionDef):raise ValueError('one function')
    fn=a.body[0]
    if fn.name!='choose' or [i.arg for i in fn.args.args]!=['x','h','left','slots','t'] or fn.decorator_list:raise ValueError('signature')
    forbidden=(ast.Import,ast.ImportFrom,ast.With,ast.While,ast.Global,ast.Nonlocal,ast.ClassDef,
               ast.AsyncFunctionDef,ast.Try,ast.Raise,ast.Delete,ast.Yield,ast.YieldFrom)
    for n in ast.walk(a):
        if isinstance(n,forbidden):raise ValueError('syntax')
        if isinstance(n,ast.Attribute) and n.attr not in ('append','get','count','index','items','values','keys'):raise ValueError('attribute')
        if isinstance(n,ast.Name) and n.id.startswith('_'+'_'):raise ValueError('name')
    return hashlib.sha256(f.read_bytes()).hexdigest()

if __name__=='__main__':
    cmd,k=sys.argv[1:]
    if cmd=='read':print(brief())
    elif cmd=='seal':
        h=inspect(k)
        f=OUT/(k+'.json')
        row=dict(name=k,source=h,at=time.time_ns(),plan=hashlib.sha256((OUT/'plan.json').read_bytes()).hexdigest())
        with f.open('x',encoding='utf-8') as fp:json.dump(row,fp,sort_keys=True)
        print('Locked',h)
