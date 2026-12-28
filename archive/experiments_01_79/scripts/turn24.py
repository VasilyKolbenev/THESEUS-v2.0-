"""One game screen at a time."""
from nous.folio24 import Path, IDS, load, put, run, advance, morning, final_answer
import sys,json
from urllib.parse import unquote
sys.stdout.reconfigure(encoding='utf-8')
here=Path(__file__).parent
root=Path((here/'runtime'/'folio24.txt').read_text(encoding='utf-8').strip())
code=sys.argv[1]
from nous.repeat24 import MAP
i,h,k=({v:key for key,v in IDS.items()}|MAP|{'1024':(2,'event','book'),'1035':(2,'event','later')})[code]
folder=root/code
n=int(sys.argv[2])
limit=4 if k=='run' else 1
if not 1<=n<=limit:raise ValueError('screen')
if len(sys.argv)>3:
    try:
        a=json.loads(unquote(sys.argv[3]))
        if k=='run':
            s=run(folder,i,h,n-1)
            if load(folder/f'q{n}.json')!=morning(s):raise ValueError('changed screen')
            advance(s,a)
        else:
            load(folder/'q1.json')
            final_answer(a)
        put(folder/f'a{n}.json',a)
        if n<limit:put(folder/f'q{n+1}.json',morning(s))
        print('OK',n)
        n+=1
    except Exception as e:
        print('ERROR',str(e));raise SystemExit(1)
if n<=limit:print(json.dumps(load(folder/f'q{n}.json'),ensure_ascii=False))
