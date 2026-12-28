"""Resume the main lineage after the experiment. Keep the recording read-only."""
from . import field70 as f,future70 as u
from .life65 import dump,save,read,sha,check,digest
import audit70
def offline(root,tail=()):
    page,js,css=[(root/'web'/('cedar70.'+k)).read_text('utf-8') for k in ('html','js','css')]
    entries=[read(root/'results/cedar70'/(f+'.json')) for f in ('play','audit','replicas')]
    entries[0]['tape'].extend(tail)
    code='window.CEDAR70='+dump(entries).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar70.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar70.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()


def prepare():
    z,mods,*_=u.locked()
    end=read(f.STOP)
    audit=audit70.report()
    s=u.snapshot(14552)
    check(sha(s)==end['snapshots']['14552'],'checkpoint')
    ck=read(s)
    state,head,receipt=ck['state'],ck['parent'],ck['receipt']
    check(head==end['head']==sha(u.frame(1760)),'head')
    check(digest(state)==read(u.frame(1760))['state'],'state')
    info=state['identity']
    check(info['source']==sha(f.LOCK),'decision')
    decision=audit['participants']['h7']['response']
    # Preserve the old snapshot. Apply a nomination only to the new, separate period.
    info.update(previous=info['version'],after=sha(audit70.REPORT),position=decision['position'],since=14553)
    if decision['nominate']!='-':info['version']=int(decision['nominate'])
    return z,mods['h7'],state,head,receipt

def resume(n=1,folder=None):
    check(type(n) is int and 1<=n<=32,'bounded continuation')
    z,m,state,head,receipt=prepare()
    files=sorted(folder.glob('batch-*.json'))
    tail=[]
    size=len(files)+n
    for j,c in enumerate(f.script(z['seed'],512+size)[512:]):
        row,receipt=u.batch(state,c,head,receipt,m)
        path=folder/f'batch-{1761+j:08}.json'
        row['transition']=state['identity']['after']
        if j<len(files):check(path==files[j] and read(path)==row,'damaged life')
        else:save(path,row)
        head=sha(path)
        tail.append(u.compact(row))
    return state,tail
def extend(n=1,show=False,base=None):
    folder=f.ROOT/'runtime/cedar70' if base is None else base
    state,tail=resume(n,folder)
    path=folder/f'view-{state["age"]}.html'
    data=offline(f.ROOT,tail)
    if path.exists():check(path.read_bytes()==data,'viewer changed')
    else:
        with path.open('xb') as stream:stream.write(data)
    if show:
        import webbrowser
        webbrowser.open(path.resolve().as_uri())
    return path
if __name__=='__main__':
    import sys
    print(extend(1,'--open' in sys.argv))
