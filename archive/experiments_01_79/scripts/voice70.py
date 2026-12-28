"""Participant console, one file per stage. Phase 1 never imports participant code."""
import ast,sys
from random import SystemRandom
from nous import field70 as f
from nous.life65 import read,sha,check,digest
ROOT,OUT=f.ROOT,f.OUT
def proposal(i):return ROOT/'nous'/f'{i}_70.py'
def paper(i,stage):return OUT/i/(stage+'.json')
def brief(i):
    base=(ROOT/'BRIEF-70.txt').read_text('utf-8')
    data=[] if i=='n4' else f.past_records()
    rows=[''.join(map(str,x))+f' {a} {e} {b}' for x,a,e,b in data]
    return base+'\nAvailable records in chronological order (x action discrepancies reference)\n'+('\n'.join(rows) or '(none)')
def plan(write=False):
    f.origin()
    if write:check(not f.PLAN.exists(),'already planned')
    s=SystemRandom().getrandbits(52) if write else read(f.PLAN)['seed']
    seeds=[s+100+j for j in range(16)]
    fixed={p:sha(ROOT/p) for p in ('voice70.py','nous/field70.py','BRIEF-70.txt','PROTOCOL-70.md')}
    return f.stamp(f.PLAN,dict(seed=s,replicas=seeds,origin=f.BASE,files=fixed,
        inputs={i:digest(brief(i)) for i in f.IDS},live=digest(f.script(s,512)),trial=digest(f.script(s+1,256)),
        blind=digest(f.script(s+2,256)),shuffle=s+3,primary='h7'),write,0)
def validate(i):
    src=proposal(i).read_text('utf-8')
    tree=ast.parse(src)
    check(len(src.splitlines())<=105 and len(tree.body)==6,'size or structure')
    headers={}
    for node,key in zip(tree.body,['TITLE','WHY','NAMES','RULE']):
        check(isinstance(node,ast.Assign) and len(node.targets)==1 and node.targets[0].id==key,key)
        headers[key]=ast.literal_eval(node.value)
    names=headers['NAMES']
    check(type(names)==tuple and len(set(names))==len(names) in (0,2,3),'names')
    check(all(type(a)==str and a.strip() for a in [*names,headers['TITLE'],headers['WHY'],headers['RULE']]),'text')
    allowed='sum min max any all int float bool abs range enumerate zip len round sorted list tuple dict set reversed divmod'.split()
    attrs='append get count index items values keys add'.split()
    for node,name,args in zip(tree.body[4:],['act','criterion'],['k x h p left slots t','c']):
        check(isinstance(node,ast.FunctionDef) and node.name==name and not node.decorator_list,'function')
        check([a.arg for a in node.args.args]==args.split() and not (node.args.defaults or node.args.kwonlyargs or node.args.vararg or node.args.kwarg or node.args.posonlyargs),'parameters')
        for q in ast.walk(node):
            check(not isinstance(q,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.While,ast.Try,ast.Lambda,ast.ClassDef,ast.With,ast.Raise,ast.Delete,ast.AsyncFunctionDef)),'syntax')
            if isinstance(q,ast.FunctionDef):check(q is node,'helper')
            if isinstance(q,ast.Name):check('__' not in q.id,'identifier')
            if isinstance(q,ast.Attribute):check(q.attr in attrs,'attribute')
            if isinstance(q,ast.Call):check(isinstance(q.func,ast.Attribute) or isinstance(q.func,ast.Name) and q.func.id in allowed,'builtin')
    return headers
def seal(i,z,write=False):
    validate(i)
    return f.stamp(paper(i,'proposal'),dict(source=sha(proposal(i)),brief=z['inputs'][i],plan=sha(f.PLAN)),write,z['at'])
if __name__=='__main__':
    cmd,*args=sys.argv[1:]
    z=plan(cmd=='--plan')
    if cmd=='--plan':print('Planned',sha(f.PLAN))
    else:
        i=args[0]
        check(i in f.IDS,'id')
        if cmd=='read':print(brief(i))
        elif cmd=='seal':seal(i,z,True);print('Locked')
        else:
            from nous.ballot70 import respond
            respond(cmd,i,args[1:])
