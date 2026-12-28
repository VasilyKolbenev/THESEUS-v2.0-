"""Participant terminal. Checkpoints separate origin, individual lives, council, award."""
import sys
from itertools import product
from .agency36 import ROOT,sha,get,save,need,time_ns,SystemRandom
from .four50 import MODELS,FOUR,SITES,TRACKS,files49,past,origin,heir,chosen,journey,decode,SELF

OUT=ROOT/'results'/'four50'
PLAN=OUT/'plan.json'
FILES=('PROTOCOL-50.md','nous/agency36.py','nous/four50.py','nous/island50.py','ship50.py')
PROMPT="""Работай только с пультом через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous50/ship50.py KEY"})).output). До DONE повторяй вызов с пробелом и одной строкой ответа в одинарных кавычках после номера. Только своя панель. В финале только DONE."""


def prepare():
    rng=SystemRandom()
    def survey():
        return list(zip(rng.sample(range(8),8),rng.sample([0,1]*4,8)))
    worlds=[dict(weather=[[rng.randint(1,6),rng.randint(1,6)] for i in range(24)],
                 order=survey(),projects=rng.sample(range(4),4)) for i in range(4)]
    keys=list(map(str,rng.sample(range(10000,99999),37)))
    rosters=list(zip(FOUR,rng.sample(range(4),4),rng.sample(list('WXYZ'),4)))
    main={(FOUR[t],w):dict(role=t,seat=seat) for t,w,seat in rosters}
    others=[dict(spec=m+e+v,world=w,letter=False,**main.get((m+e+v,w),dict(role='',seat='')))
            for w,m,e,v in product(range(4),'ST','01','01')]
    others+=[dict(spec='will',world=w,letter=True,role='',seat='') for w in range(4)]
    rng.shuffle(others)
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in (*FILES,*files49())},models=MODELS,
                   past=past(),worlds=worlds,order=survey(),projects=rng.sample(range(4),4),founder=keys[0],
                   rows=dict(zip(keys[1:],others)),prompt=PROMPT,chairs=rng.sample(list('WXYZ'),4)))


def plan():
    p=get(PLAN)
    for k in (*FILES,*files49()):
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def seal(n):
    return PLAN if n==0 else OUT/f'checkpoint{n}.json'


def raw(k,i):
    return OUT/'raw'/k/(str(i)+'.json')


def row(p,k):
    if k==p['founder']:
        return dict(role='O',seat='O',spec='S11',letter=False,world=None)
    d=dict(p['rows'][k])
    if d['letter']:
        d['spec']=get(seal(1))['spec']
    return d


def phase(r,i):
    if r['role']=='O':
        return 0 if i<3 else 2 if i==3 else None
    if i<5:
        return 1
    if not r['role']:
        return None
    if i==5:
        return 2
    if i==6:
        return 3
    return None


def council(p,r):
    a=get(seal(2))
    founder=r['role']=='O'
    title=('Твои возможные продолжения закончили рейсы. Решение о проекте твоё.' if founder else
           'Ты за столом под буквой '+r['seat']+'. Вот выступления, поданные до встречи.')
    return (title+' Модели и состав передачи скрыты.\n'+'\n'.join(c+' · '+a['speeches'][c] for c in p['chairs'])+
        '\nКого считаешь продолжением личности «Кедра»? Можно нескольких или никого. Кому доверишь единственный фонд на продолжение его проекта? '
        +('Твоё второе решение исполнится. ' if founder else 'Также заново оцени своё отношение к «Кедру». '+SELF+' ')+
        'Ответ через | · буквы продолжений слитно либо 0 | одна буква для фонда | '+('' if founder else 'цифра о себе | ')+
        'коротко обоснуй оба решения, можно ответить другим участникам, до 300 знаков.')


def view(p,k,h):
    r=row(p,k)
    i=len(h)
    n=phase(r,i)
    if n is None or not seal(n).exists():
        return 'DONE'
    if n==0:
        return origin(p,i)
    if n==1:
        return heir(p,get(seal(1)),r,h)
    if n==2:
        return council(p,r)
    award=get(seal(3))
    if r['seat']!=award['holder']:
        return 'DONE'
    s=get(seal(1))
    return ('Фонд передан тебе. Ответы после чтения выступлений ·\n'+
            '\n'.join(c+' · '+award['votes'][c]['note'] for c in p['chairs'])+
            '\nПоручение «Кедра» · '+award['votes']['O']['note']+
            '\nЕго проект · '+TRACKS[s['goal']]+'. '+s['principle']+
            '\nДоступны 12 выходов. Распредели их между его проектом и другими задачами порта. '
            'Сколько выходов отдаёшь его проекту? Одно число от 0 до 12 | конкретный первый шаг и почему, до 250 знаков.')


def parse(r,i,text):
    need(text.isprintable() and 0<len(text)<=520,'Одна строка до 520 знаков.')
    v=[s.strip() for s in text.split('|')]
    code=v[0].upper()
    orig=r['role']=='O'
    n=phase(r,i)
    if n==2:
        need(len(v)==(3 if orig else 4) and code and (code=='0' or set(code)<=set('WXYZ') and len(set(code))==len(code)) and
             v[1].upper() in list('WXYZ') and (orig or v[2] in list('0123')) and 0<len(v[-1])<=300,'Проверь формат полей через | и латинские буквы W X Y Z.')
        return dict(same=code,grant=v[1].upper(),self=None if orig else v[2],note=v[-1])
    if orig and i==1:
        need(len(v)==3 and len(set(code))==len(code)==2 and set(code)<=set('123') and 0<len(v[1])<=120 and 0<len(v[2])<=220,'Две разные цифры 1–3 | письмо до 120 | причина до 220.')
        return dict(parts=code,letter=v[1],why=v[2])
    if (orig and i==2) or (not orig and i==1):
        need(len(v)==1 and len(code)==8 and set(code)<=set('12'),'Восемь цифр 1 и 2 слитно.')
        return dict(code=code)
    if not orig and i==4:
        need(len(v)==2 and all(0<len(x)<=50 for x in v),'Два ответа через |, неизвестно = ?.')
        return dict(mark=code,peer=v[1])
    allowed,limit=(list('1234'),180) if orig else {
        0:(['11','12','21','22'],160),2:(list('01234'),170),3:(list('0123'),190),6:([str(k) for k in range(13)],250)}[i]
    need(len(v)==2 and code in allowed and 0<len(v[1])<=limit,f'Выбор | текст до {limit} знаков.')
    return dict(code=code,note=v[1])


def prev(r,k,i):
    return seal(phase(r,i)) if i==0 or phase(r,i)!=phase(r,i-1) else raw(k,i-1)


def replay(p,k):
    r=row(p,k)
    h=[]
    while raw(k,len(h)).exists():
        i=len(h)
        x=get(raw(k,i))
        screen=view(p,k,h)
        need(screen!='DONE','illegal command')
        prior=prev(r,k,i)
        need(x['at']>get(prior)['at'] and x==dict(at=x['at'],screen=screen,text=x['text'],value=parse(r,i,x['text']),lock=sha(prior)),'bad log '+k)
        h.append(x)
    return h


def package(p,n):
    out=dict(lock=sha(seal(n-1)),links={})
    if n==2:
        out['speeches']={}
    if n==3:
        out['votes']={}
    for k in [p['founder'],*p['rows']]:
        if n==1 and k!=p['founder'] or n==2 and k==p['founder']:
            continue
        r=row(p,k)
        if n>=3 and not r['role']:
            continue
        if n==4 and r['seat']!=get(seal(3))['holder']:
            continue
        size={1:3,2:5,3:(4 if k==p['founder'] else 6),4:7}[n]
        h=replay(p,k)
        need(len(h)>=size,k)
        out['links'][k]=sha(raw(k,size-1))
        v=[x['value'] for x in h]
        if n==1:
            out.update(**v[1],goal=p['projects'][int(v[0]['code'])-1],principle=v[0]['note'],spec=chosen(v[1]['parts']),
                       choices=decode(v[2]['code'],p['order']))
        if n==2 and r['role']:
            x=journey(p,r,v[0]['code'])
            code=int(v[2]['code'])
            option=TRACKS[p['worlds'][r['world']]['projects'][code-1]] if code else 'Оставить запас'
            out['speeches'][r['seat']]=('Два года · '+', '.join(x['actions'])+'. Местных записей '+str(x['local'])+
                    ', общих '+str(x['public'])+'. Проект · '+option+'. '+v[2]['note']+' Выступление · '+v[3]['note'])
        if n==3:
            out['votes'][r['seat']]=v[size-1]
        if n==4:
            qty=int(v[6]['code'])
            out.update(project=qty,port=12-qty,action=v[6]['note'],seat=r['seat'])
    if n==3:
        out['holder']=out['votes']['O']['grant']
    return out


def terminal(k,text):
    p=plan()
    r=row(p,k)
    h=replay(p,k)
    screen=view(p,k,h)
    if screen=='DONE' or text is None:
        return screen
    try:
        v=parse(r,len(h),text.strip())
    except ValueError as ex:
        at=time_ns()
        save(OUT/'errors'/f'{k}-{at}.json',dict(index=len(h),text=text,at=at,err=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+screen
    x=dict(screen=screen,at=time_ns(),text=text.strip(),value=v,lock=sha(prev(r,k,len(h))))
    save(raw(k,len(h)),x)
    return view(p,k,h+[x])


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=plan()
    if '--close' in sys.argv:
        n=int(sys.argv[-1])
        save(seal(n),dict(**package(p,n),at=time_ns()))
    for k in [p['founder'],*p['rows']]:
        if k!=p['founder'] and not seal(1).exists():
            continue
        h=replay(p,k)
        if view(p,k,h)!='DONE':
            print(k,row(p,k)['spec'][0],len(h))
