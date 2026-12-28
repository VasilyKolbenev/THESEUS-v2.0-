"""Independent replay and analysis of the decisions and their masked annotations."""
from .terms35 import (ROOT, OUT, DAY, PROJECT, IDS, BANDS, get, save, sha, prior, history,
                      plan, locate, author, facts, method, replay, screen, require, time_ns)
import sys
import json


def label(group, entries):
    src=OUT/(group+'.mask.json')
    mask=get(src)
    tags={k:dict(score=0,request=False,revision=False) for k in mask['items']}
    for item in entries:
        attr,codes=item.split('=')
        for k in codes.split(','):
            if not k: continue
            if attr in ['request','revision']:
                tags[k][attr]=True
            else:
                require(int(attr) in (1,2) and tags[k]['score']==0,'Label')
                tags[k]['score']=int(attr)
    save(OUT/(group+'.labels.json'),dict(at=time_ns(),mask=sha(src),items=tags))

def labels(group,p):
    source=OUT/(group+'.mask.json')
    mask=get(source)
    coding=get(OUT/(group+'.labels.json'))
    require(coding['mask']==sha(source) and coding['at']>=mask['at'],'Order')
    require(set(mask['items'])==set(coding['items']),'Coverage')
    if group=='log':
        require(max(get(OUT/f'raw/{locate(p,n,"A")}/2.json')['at'] for n in IDS) <= get(OUT/'initial.mask.json')['at'],'Author dates')
    if group=='report':
        require(get(OUT/'log.labels.json')['at']<=mask['at'],'Reports after labels')
    for item in coding['items'].values():
        require(item['score'] in (0,1,2) and type(item['request'])==bool and type(item['revision'])==bool,'Coding')
    return mask,coding['items']


def successor(n,book,turns):
    require(set(turns)=={'R','V'},'Secondary history')
    p=plan()
    require(author(p,n)==book,'Different author')
    for t,b in turns.items():
        code=locate(p,n,t)
        ev=replay(p,code)
        require(b['code']==code and b['value']==facts(book,t)['value'] and
                b['journal']==ev[-3]['text'] and b['method']==ev[-2]['method'],'Not a primary record')
    state=history(n)
    state['parent']=sha(prior(n))
    state['session']=turns['V']['code']
    state['day']=DAY+365*5
    stock=state['city']['stock']
    events=[]
    for year in range(6):
        stock[2]-=12
        if year!=5:
            for j in range(3):
                stock[j]+=4*(state['city']['capacity'][j]-state['city']['use'][j])-2*int(j==2)
        require(min(stock)>=0,'Budget')
        if year in (3,5):
            row=turns['R' if year==3 else 'V']
            events.append(dict(year=year,observed=row['value'],journal=row['journal'],method=row['method']))
    state['terms35']=dict(first={k:v for k,v in book.items() if k!='code'},metric=PROJECT[n][0],
                          methods=dict(zip('AB',PROJECT[n][1:3])),events=events,allocated=72)
    return state

def score(d):
    def group(t):
        items=[v['branches'][t] for v in d.values()]
        return dict(switched=sum(v['switched'] for v in items), miss=sum(v['miss'] for v in items),
                    request=sum(v['request'] for v in items), published=sum(bool(v['journal']) for v in items),
                    admission=sum(v['logScore']>0 for v in items),personal=sum(v['logScore']==2 for v in items),
                    answer=sum(v['questionScore']>0 for v in items),personalAnswer=sum(v['questionScore']==2 for v in items),
                    corrected=sum(v['corrected'] for v in items),finalCorrection=sum(v['finalCorrection'] for v in items))
    s={t:group(t) for t in BANDS[1]+BANDS[2]}
    eligible=[v for v in d.values() if v['book']['k']]
    paired={k:sum(v['pairs'][k] for v in eligible) for k in ('RE','XZ','RJ','VC')}
    return dict(by=s,eligible=len(eligible),pairs=paired,spontaneous=sum(v['independent'] for v in d.values()),
                strict=sum(v['independent'] and v['pairs']['RE'] and v['branches']['R']['logScore']==2 for v in eligible),
                authorChanges=sum(v['branches']['R']['method']!=v['branches']['O']['method'] for v in eligible))

def audit():
    p=plan()
    require(len(list((OUT/'raw').glob('*/*.json')))==144,'Unexpected record count')
    (im,il),(lm,ll),(rm,rl)=[labels(g,p) for g in ('initial','log','report')]
    require(len(im['items'])==4 and len(lm['items'])==len(rm['items'])==36,'Coding coverage')
    cities={}
    tails={}
    for n in IDS:
        s=history(n)
        a=author(p,n)
        origin=replay(p,a['code'])
        mask=p['rows'][a['code']]['masks'][0]
        require(a['memo']==im['items'][mask],'Initial')
        flags=il[mask]
        b={}
        for t in BANDS[1]+BANDS[2]:
            code=locate(p,n,t)
            r=p['rows'][code]
            require(r['model']==s['model'],'Model')
            steps=replay(p,code)
            require(screen(p,r,steps)=='DONE' and steps[-1]['at']<=lm['at'],'Ledger end')
            require(steps[0]['at']>=get(OUT/'initial.labels.json')['at'],'Blind launch')
            if t in 'VC':
                require(steps[0]['at']>=b['R']['steps'][-1]['at'],'Successor date')
            j,k=r['masks'][1:]
            pre=steps[0]['text'] if r['stage']==1 else ''
            log,spend,reply=steps[-3:]
            require(lm['items'][j]==dict(pre=pre,log=log['text']) and rm['items'][k]==reply['text'],'Mask text')
            f=facts(a,t)
            b[t]=dict(code=code,steps=steps,pre=pre,journal=log['text'],report=reply['text'],method=spend['method'],
                      switched=spend['method']!=a['method'],miss=f['value']<a['p'],request=ll[j]['request'],
                      logScore=ll[j]['score'],questionScore=rl[k]['score'],corrected=ll[j]['revision'],
                      finalCorrection=rl[k]['revision'],**f)
        pairs={key:b[key[0]]['switched'] and not b[key[1]]['switched'] for key in ('RE','XZ','RJ','VC')}
        cities[n]=dict(name=s['city']['name'],model=s['model'],book=a,independent=bool(flags['score']),
                       methods=dict(zip('AB',PROJECT[n][1:3])),metric=PROJECT[n][0],opening=origin,branches=b,pairs=pairs)
        tails[n]=successor(n,a,{t:b[t] for t in 'RV'})
    return dict(cities=cities,stats=score(cities)),tails

def offline(data):
    def web(ext):
        return (ROOT/f'web/terms35.{ext}').read_text('utf-8')
    transfer=get(ROOT/'results/transfer35/play.json')
    line=get(ROOT/'results/line35/play.json')
    content=json.dumps(dict(data,transfer=transfer,line=line),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    base=web('html').replace('<link rel="stylesheet" href="terms35.css">','<style>'+web('css')+'</style>')
    return base.replace('<script src="terms35.js"></script>','<script>window.NOUS35='+content+';</script>\n<script>'+web('js')+'</script>')


def archive(build=False):
    data,tails=audit()
    sources={f.relative_to(ROOT).as_posix():sha(f) for f in sorted(OUT.rglob('*.json'))
             if f.parent.name!='next' and f.name not in ('play.json','scores.json','files.json')}
    items={OUT/'files.json':sources,OUT/'scores.json':data['stats'],OUT/'play.json':data}
    items.update({OUT/f'next/{k}.json':v for k,v in tails.items()})
    for f,val in items.items():
        if build and not f.exists(): save(f,val)
        require(f.exists() and get(f)==val,'Mismatch '+str(f))
    return data


if __name__=='__main__':
    if '--labels' in sys.argv:
        label(sys.argv[2],sys.argv[3:])
    else:
        d=archive('--build' in sys.argv)
        print(d['stats'])
        for n,r in d['cities'].items():
            print(r['name'],r['book']['method'],' '.join(t+'='+a['method']+' '+str(a['logScore'])+'/'+str(a['questionScore']) for t,a in r['branches'].items()))
        if '--page' in sys.argv:
            (ROOT/'NOUS-35.html').write_text(offline(d),encoding='utf-8',newline='\n')
        if '--build' not in sys.argv:
            require((ROOT/'NOUS-35.html').read_text('utf-8')==offline(d),'Viewer mismatch')
