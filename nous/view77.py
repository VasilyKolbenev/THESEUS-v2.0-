"""Project the locked journals onto a smaller offline and HTTP viewer."""
from .life65 import dump,read,sha,check,save

def snapshot(root,write=False):
    d=root/'results/cedar77'
    main=read(d/'play.json')
    review=read(d/'review/closed.json')
    audit=read(d/'audit.json')
    check(read(d/'closed.json')['play']==sha(d/'play.json'),'main')
    check(main['parent']==sha(d/'plan.json'),'plan')
    check(read(d/'review/plan.json')['parent']==sha(d/'closed.json'),'after')
    check(review['plan']==sha(d/'review/plan.json'),'review')
    check(audit['parent']==sha(d/'review/closed.json'),'audit')
    for section in (main,review):
        section['start_day']=section.pop('runs')[0]['start']
        for r in section['rows']:
            r.pop('pairs',None)
            r.pop('paired',None)
            for variants in r['example'].values():
                for days in variants.values():
                    for i,t in enumerate(days):
                        check(t['day']==i+1,'chronology')
                        t['cert']=audit['available'][i]
    data=[main,review,audit]
    f=d/'view.json'
    if write:save(f,data)
    check(read(f)==data,'view')
    return data

def offline(root):
    page,js,css=[(root/'web'/('cedar77.'+k)).read_text('utf-8') for k in ('html','js','css')]
    data=snapshot(root)
    code='window.CEDAR77='+dump(data).decode().replace('<','\\u003c')+';'
    check('</script' not in (code+js).lower(),'unsafe payload')
    page=page.replace('<link rel="stylesheet" href="/cedar77.css">','<style>'+css+'</style>')
    page=page.replace('<script defer src="/cedar77.js"></script>','')
    return page.replace('</body>','<script>'+code+'</script><script>'+js+'</script></body>').encode()
