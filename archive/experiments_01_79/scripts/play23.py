"""Display one evening activity. Only the next screen is exposed."""
import sys,json
from urllib.parse import unquote
from nous.trade23 import player as resolve, review as replay, screen as packet, move as step, Path, load, put
sys.stdout.reconfigure(encoding='utf-8')
here=Path(__file__).parent
root=Path((here/'runtime'/'lights23.txt').read_text(encoding='utf-8').strip())
code=sys.argv[1]
i,arm=resolve(code)
if code!=str(int(code)):raise ValueError('code')
folder=root/code
t=int(sys.argv[2])
if t not in (1,2,3):raise ValueError('turn')
s=replay(folder,i,arm,t-1)
if len(sys.argv)>3:
    try:
        a=json.loads(unquote(sys.argv[3]))
        if load(folder/f'q{t}.json')!=packet(s):raise ValueError('input')
        step(s,a)
        put(folder/f'a{t}.json',a)
        if t<3:put(folder/f'q{t+1}.json',packet(s))
        print('OK',t)
        t+=1
    except Exception as e:
        print('ERROR',str(e));raise SystemExit(1)
if t<=3:print(json.dumps(load(folder/f'q{t}.json'),ensure_ascii=False))
