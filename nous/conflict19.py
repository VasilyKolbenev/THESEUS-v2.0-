"""Post hoc crossed disagreement probe in isolated copies of the final packet."""
from .paper19 import *

CASES={'i':'100','n':'010','s':'001','f':'011','e':'101','t':'110'}
def cross(bits):
    obs=packet('real')
    docs=obs['state']['papers'][0]['records']
    for i,bit in enumerate(bits):
        if bit=='1':
            docs[i]=json.loads(json.dumps(docs[i],ensure_ascii=False).replace(REPLACEMENT['real'],REPLACEMENT['alias']))
    return obs
def run_check(folder,collect):
    summary={}
    for k,bits in CASES.items():
        put(folder/k/'q16.json',cross(bits))
        if collect:
            a=load(folder/k/'a16.json')
            check(a,16)
            summary[k]=dict(bits=bits,action=a)
            print(k,bits,a['sign'],a['act'])
    if collect:put(OUT/'conflicts.json',summary)
if __name__=='__main__':run_check(Path(sys.argv[1]),len(sys.argv)>2)
