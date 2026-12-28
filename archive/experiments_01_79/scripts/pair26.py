import sys,json,time
from nous.pair26 import D,read,save,sheet,offer,digest,view
sys.stdout.reconfigure(encoding='utf-8')
code=sys.argv[1]
m=read(D/'plan.json')
i,r=m['sessions'][code]
q=sheet(i,r)
if len(sys.argv)==2:print(json.dumps(q,ensure_ascii=False))
else:
    key=sys.argv[2]
    selected=offer(i,r)[key]
    data=view(i,selected)
    save(D/(code+'.json'),dict(q=q,key=key,at=time.time_ns(),plan=digest(m),shown=data))
    print('DONE',json.dumps(data,ensure_ascii=False))
