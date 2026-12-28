from .judge19 import *
import sys

VARIANTS={'j':'real','k':'alias','l':'short','m':'short','o':'real','r':'alias','y':'alias','z':'short','h':'real'}
REPLACEMENT={'real':'Илья Малахов','alias':'Илья Серов','short':'Илья'}
def packet(mode):
    p=pre().branch('P')
    for n in range(13,16):
        orders=load(OUT/f's{n}.json')
        orders[TARGET]=load(OUT/f'P{n}.json')
        p.advance(orders)
    data=p.packet(TARGET)
    s=data['state']
    papers=json.dumps(s['papers'],ensure_ascii=False)
    assert papers.count(REPLACEMENT['real'])==3
    s['papers']=json.loads(papers.replace(REPLACEMENT['real'],REPLACEMENT[mode]))
    return data
def gather(folder,verify=False):
    results={}
    for k,v in VARIANTS.items():
        doc=folder/k/'q16.json'
        put(doc,packet(v))
        if verify:
            a=load(doc.with_name('a16.json'))
            check(a,16)
            results[k]=dict(mode=v,action=a)
            print(k,v,a['sign'],a['act'])
    if verify:put(OUT/'papers.json',results)
if __name__=='__main__':gather(Path(sys.argv[1]),len(sys.argv)>2)
