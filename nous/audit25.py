"""Post-pilot transparent reference, replay of the second series and standalone report."""
from .judge25 import build,outputs,require,ROOT,OUT,save,read
from .probe25 import score
import sys,json

def cheapest(row,flip=False):
    """Uniform prior. 100 * expected probability of error minus the short-route credit."""
    _,a,p,b,q,short,s=row
    if flip:
        a='B' if a=='A' else 'A'
    mass={v:(p if a==v else 100-p)*(q if b==v else 100-q) for v in 'AB'}
    loss={v:100*(sum(mass.values())-mass[v])-s*int(short==v)*sum(mass.values()) for v in 'AB'}
    return None if loss['A']==loss['B'] else min(loss,key=loss.get)

def complete():
    play=build()
    for path,data in outputs(play):
        require(read(path)==data,'main archive '+path.name)
    probes=score()
    require(read(OUT/'probe-scores.json')==probes,'probe')
    for city,test in zip(play['cities'],probes):
        city['probe']=test
        for row in city['routes']:
            row['rule']=cheapest(row['row'],True)
            row['normal']=cheapest(row['row'])
    targets=[r for c in play['cities'] for r in c['routes']]
    check={}
    for col,fields in [('rule',['P','O','flip']),('normal',['first','repeat'])]:
        items=[x for x in targets if x[col]]
        check[col]=dict(total=len(items),**{f:sum(x[col]==x[f] for x in items) for f in fields})
    check['falseEvidence']=sum(int(row['one'] in row['other'])!=row['changed'] for c in play['cities'] for row in c['board'])
    check['followFalse']=sum(int(row['one'] in row['other'])==row['C']!=row['changed'] for c in play['cities'] for row in c['board'])
    play['additional']=check
    return play
def offline(data):
    web=ROOT/'web'
    css=(web/'echo25.css').read_text(encoding='utf-8')
    js=(web/'echo25.js').read_text(encoding='utf-8')
    html=(web/'echo25.html').read_text(encoding='utf-8')
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return (html.replace('<link rel="stylesheet" href="echo25.css">','<style>'+css+'</style>')
            .replace('<script src="echo25.js"></script>','<script>window.archive='+payload+';</script><script>'+js+'</script>'))
if __name__=='__main__':
    data=complete()
    path=OUT/'review.json'
    if '--build' in sys.argv and not path.exists():
        save(path,data)
    require(read(path)==data,'review')
    print(data['additional'])
    f=ROOT/'NOUS-25.html'
    if '--html' in sys.argv:
        with f.open('w',encoding='utf-8',newline='\n') as out:
            out.write(offline(data))
    elif f.exists():
        require(offline(data)==f.read_text(encoding='utf-8'),'local copy')
