"""One local game packet per call. Participants can submit a JSON answer in a URL-encoded argument."""
import sys,json,re,os
from pathlib import Path
from urllib.parse import unquote
from nous.seat22 import check
sys.stdout.reconfigure(encoding='utf-8')
here=Path(__file__).parent
box=Path((here/'runtime'/'seats22.txt').read_text(encoding='utf-8').strip())
name=sys.argv[1]
aliases={'k':'blank','w':'transfer','h':'alpha','j':'beta','z':'real','b':'cross'}
if len(name)==2 and name[0] in aliases:name=aliases[name[0]]+name[1]
if not re.fullmatch('(g|alpha|beta|cross|real|self|advisor|stay|twin|blank|transfer|join)[1-4]',name):raise ValueError(name)
folder=box/name
index=int(sys.argv[2])
def read(n):
    return json.loads((folder/f'q{n}.json').read_text(encoding='utf-8'))
if len(sys.argv)>3:
    try:
        a=json.loads(unquote(sys.argv[3]));check(a,read(index))
        dest=folder/f'a{index}.json'
        if dest.exists():
            if json.loads(dest.read_text(encoding='utf-8'))!=a:raise ValueError('fixed')
        else:
            with dest.open('x',encoding='utf-8') as out:json.dump(a,out,ensure_ascii=False)
        print('OK',index)
        index+=1
    except Exception as e:
        print('ERROR',str(e));raise SystemExit(1)
if (folder/f'q{index}.json').is_file():print(json.dumps(read(index),ensure_ascii=False))
