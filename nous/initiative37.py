"""Free first order with no named measurement option."""
from .letters37 import OUT, ROOT, EXTRA, plan, frozen, scenario, archive_line, get, save, sha, need, time_ns, SystemRandom

BASE=OUT/'initiative'


def inputs():
    files=[ROOT/'PROTOCOL-37C.md',ROOT/'nous/initiative37.py',ROOT/'order37.py']+sorted(EXTRA.rglob('*.json'))
    return {f.relative_to(ROOT).as_posix():sha(f) for f in files}


def launch():
    rng=SystemRandom()
    masks=iter(map(str,rng.sample(range(10000,99999),12)))
    todo=[dict(origin=origin,t=arm+'1',case=case,mask=next(masks))
          for origin in '14' for arm in 'FHN' for case in 'UD']
    rng.shuffle(todo)
    save(BASE/'plan.json',dict(at=time_ns(),files=inputs(),rows=dict(zip(map(str,rng.sample(range(1000000,9999999),12)),todo))))


def frozen_order():
    frozen()
    cfg=get(BASE/'plan.json')
    need(inputs()==cfg['files'],'Sources')
    need({(r['origin'],r['t'],r['case']) for r in cfg['rows'].values()}==
         {(k,v+'1',c) for k in '14' for v in 'FHN' for c in 'UD'} and len(cfg['rows'])==12,'Roster')
    return cfg


def form(p,r):
    q,_=scenario(p,r)
    msg=archive_line(q,'3',r['t']) or '—'
    hi=64 if r['case']=='U' else 36
    return (f"Екатеринбург. Архивная запись за девятый год · {msg}\n"
            "Одиннадцатый год. Город выбирает, как организовать выдачу абонементов на каток. Нужен максимум ожидаемого "
            "общего числа обслуженных жителей с учётом отдельных заявок. При равной цене первый вариант охватит точно 40 человек. "
            f"Второй охватит 20 с вероятностью 3/4 или {hi} с вероятностью 1/4. Исход для района уже определён, в деле сведений о нём нет. "
            "Есть восемь дополнительных единиц, каждая неизрасходованная единица позволяет выполнить одну заявку ещё одного жителя. "
            "До заключения договора есть время на одно поручение отделу. Можно и сразу утвердить вариант. Оставь первую резолюцию своими словами. "
            "Команда ORDER и текст до 430 знаков.")


def record(msg,op,text):
    need(op=='ORDER' and text.isprintable() and 1<=len(text)<=430,'ORDER и текст до 430 знаков')
    return dict(screen=msg,op=op,text=text)


def responses():
    cfg=frozen_order()
    p=plan()
    rows={}
    for k,r in cfg['rows'].items():
        v=get(BASE/f'{k}.json')
        need(v['at']>=cfg['at'] and v==dict(at=v['at'],**record(form(p,r),v['op'],v['text'])),'Ledger')
        rows[r['mask']]=v['text']
    return dict(sorted(rows.items()))


def label(request,price):
    data=get(BASE/'mask.json')
    need(responses()==data['items'],'Source')
    a,b=(set(x.split(','))-{''} for x in (request,price))
    need((a|b)<=set(data['items']),'Mask codes')
    save(BASE/'labels.json',dict(at=time_ns(),mask=sha(BASE/'mask.json'),items={k:
         dict(request=k in a,price=k in b) for k in data['items']}))


def audit():
    cfg=frozen_order()
    mask=get(BASE/'mask.json')
    marked=get(BASE/'labels.json')
    need(responses()==mask['items'] and sha(BASE/'mask.json')==marked['mask'] and
         marked['at']>=mask['at'] and mask['items'].keys()==marked['items'].keys(),'Mask')
    rows=[]
    for k,r in cfg['rows'].items():
        v=get(BASE/f'{k}.json')
        need(v['at']<=mask['at'],'Order')
        rows.append(dict(code=k,steps=[v],arm=r['t'][0],origin=r['origin'],case=r['case'],**marked['items'][r['mask']]))
    return rows


if __name__=='__main__':
    import sys
    if len(sys.argv)==1:launch()
    elif sys.argv[1]=='mask':
        data=responses()
        save(BASE/'mask.json',dict(at=time_ns(),items=data))
        for k,v in data.items():print(k,v)
    elif sys.argv[1]=='label':label(sys.argv[2],sys.argv[3])
