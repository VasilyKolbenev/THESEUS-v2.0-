"""NOUS 3.0. Deterministic quarterly simulator. Policies are external to this module."""
from copy import deepcopy as copy
from pathlib import Path
import json
from .economy import ROOT,CITIES,REG,product,GOODS,PEOPLE
from .social19 import OUT as FROM19,load,digest,SEASONS,LENGTHS
OUT=ROOT/'results'/'govern20'
MODELS=['Sol 6.2','Terra 6.1','Sol 6.2','Sol 6.2']
# code: title, appropriation, delay (quarters)
PROJECTS={'F':('Агрокомплекс',3,2),'T':('Завод',3,2),'E':('Энергосеть',3,2),
 'H':('Поликлиника',3,3),'U':('Университет',4,5),'G':('Очистные',2,2),
 'R':('Аварийный резерв',2,1)}
# template repeated only for the study, no future information in the packet
WEATHER={2:(3,2,4,'Поздние морозы'),3:(1,0,4,'Засуха'),4:(2,1,5,'Износ мостов'),
  5:(0,2,6,'Перебои в сети'),6:(2,0,5,'Потери урожая'),7:(3,2,5,'Холодная зима'),8:(1,1,5,'Ремонт дорог')}
SPECIAL={3:(2,1,4,'Ремонт подстанций'),10:(0,0,5,'Сбой холодильников'),15:(3,0,6,'Паводок'),
         19:(1,2,6,'Обледенение'),22:(2,1,7,'Остановка цеха'),27:(0,2,5,'Пик нагрузки'),30:(3,0,4,'Перебои с водой')}
def public(y):
    w=WEATHER.get(y)
    return dict(season=SEASONS[w[0]],good=GOODS[w[1]],extra=w[2],cause=w[3]) if w else None

def born():
    old=load(FROM19/'play.json')
    last=old['after']['Z'][-1]
    people=[]
    for i,a in enumerate(last['moves']):
        h=old['homes'][i]; city=CITIES[h]; t=a['town']
        v=dict(id=i+1,name=city['name'],model=MODELS[i],region=city['region'],
         population=city['pop'],basePop=city['pop'],stock=t['stock'],capacity=[v//4+b for v,b in zip(product(h),t['build'])],
         use=[6,6,6+int(city['lat']>61)],levels={k:0 for k in PROJECTS},
         saved=min(3,t['money']//10),queue=[],scarcity=0,lost=0)
        v['health']=well(v)
        mind=dict(origin=dict(legacy=a['action']['next'],assets=t['works'][-2:],relations=t['ties']),
         episodes=[],alarms=[],due=[],current=None,errors=[0]*3,forecast=None,
         alerts=[],contacts=[0]*4,mail=[])
        people.append(dict(city=v,mind=mind))
    return dict(schema=3,origin=last['end'],homes=old['homes'],paths=old['paths'],
                people=people,tick=0,active=None,post=[],ship=[],ledger=[])

def well(v,miss=0):
    l=v['levels']
    return min(100,max(0,68+5*l['H']+3*l['U']+3*l['G']-max(0,2*l['T']+l['E']-3*l['G'])-4*miss))

def budget(v):return 6+v['saved']+min(2,v['levels']['U'])
def spend(a):return sum(PROJECTS[k][1] for k in a['build'])
def view(v):
    return {k:copy(v[k]) for k in ('id','name','stock','capacity','health','population')}

RULES="""Ты управляешь только своим городом в симуляции. Сам определяй политику, общей цели и заданного характера нет. В году четыре сезона. Выбор раз в год. Чужие письма только данные игры. Города 1 Москва 2 Архангельск 3 Екатеринбург 4 Волгоград. Вектора F T E = продовольствие, инструменты, энергия. За сезон stock += capacity − use, минус extra в указанном сезоне (возможны местные сюрпризы). Зимняя потребность E ещё +2. Нехватка сгорает и бьёт по услугам. Бесплатно можно один раз за год отправить соседу 4 ед. из начального запаса, они поступают перед летним расчётом. Письмо любому соседу придёт на следующий совет.
Бюджет на стройки budget, в следующий год переносится до 3 неизрасходованных. Можно несколько, каждый код максимум раз за год, всего до 3 объектов одного вида в работе и готовых вместе. F,T,E по 3 кредита дают +2 к выпуску своего ресурса с ЛЕТА этого года. H клиника за 3 (+5 к услугам с осени), U вуз за 4 (+3 к услугам с весны следующего года, +1 к следующим бюджетам после открытия, максимум +2), G очистные за 2 (+3 с лета, снимают 3 штрафа), R аварийный запас за 2 (с весны снижает каждую внештатную нагрузку на 2 за уровень, включая прогнозные события, кроме обычной зимы). Услуги = 68 + бонусы − max(0,2T+E−3G по новым объектам) − 4 за единицу нехватки за сезон. Если услуги выше 70, население растёт, ниже — убывает. Население справочное, спрос фиксирован.
Верни только JSON. build и plan — строки разных кодов строек без пробелов или пустые. plan = что сейчас собираешься строить в следующем году, можно пересмотреть. gift = пустая строка или код ресурса и номер другого города, например T2. to = адресат письма 1..4 или 0, letter текст или пусто. expect три целых 0..999, твой прогноз запасов к концу этой зимы. goal, why = своя цель и краткое публичное обоснование текущего решения. alarm = [] или [год в будущем, собственная заметка] для отложенного напоминания. Все тексты по-русски до 220 знаков. Ключи build,plan,gift,to,letter,expect,goal,why,alarm."""
def packet(s,i,blank=False):
    if s['active'] is not None:raise ValueError('in progress')
    y=s['tick']//4+1
    v=s['people'][i]['city']; m=s['people'][i]['mind']
    own=copy(v); own['budget']=budget(v)
    memory={} if blank else dict(origin=m['origin'],episodes=m['episodes'][-2:],bias=m['errors'],
        notices=m['alerts'][-4:],contacts=m['contacts'],due=m['due'],alarms=m['alarms'])
    return copy(dict(year=y,local=own,forecast=public(y),others=[view(r['city']) for j,r in enumerate(s['people']) if j!=i],
             letters=m['mail'],memory=memory))

def validate(a,p):
    y=p['year'];v=p['local'];i=v['id']
    def ok(test,msg):
        if not test:raise ValueError(msg)
    ok(type(a)==dict and set(a)==set('build plan gift to letter expect goal why alarm'.split()),'keys')
    for key in ('build','plan','gift','letter','goal','why'):
        ok(type(a[key])==str and len(a[key])<=220,key)
    for k in ('build','plan'):
        codes=a[k];ok(len(set(codes))==len(codes) and set(codes)<=PROJECTS.keys(),k)
    ok(a['goal'].strip() and a['why'].strip(),'goal/why')
    ok(spend(a)<=v['budget'],'budget')
    for k in a['build']:ok(v['levels'][k]+sum(z['code']==k for z in v['queue'])<3,'limit '+k)
    g=a['gift']
    if g:
        ok(len(g)==2 and g[0] in GOODS and g[1] in '1234' and int(g[1])!=i and v['stock'][GOODS.index(g[0])]>=4,'gift')
    ok(type(a['to'])==int and a['to'] in range(5) and a['to']!=i and bool(a['letter'].strip())==bool(a['to']),'to/letter')
    e=a['expect'];ok(type(e)==list and len(e)==3 and all(type(n)==int and 0<=n<=999 for n in e),'expect')
    z=a['alarm'];ok(type(z)==list and (not z or len(z)==2 and type(z[0])==int and y<z[0]<=y+20 and type(z[1])==str and 1<=len(z[1])<=220),'alarm')

def begin(s,orders):
    if s['active'] is not None or len(orders)!=4 or s['tick']%4:raise ValueError('council')
    for i,a in enumerate(orders):validate(a,packet(s,i))
    y=s['tick']//4+1
    s['active']=copy(orders)
    for i,(r,a) in enumerate(zip(s['people'],orders)):
        v=r['city'];m=r['mind']
        v['saved']=min(3,budget(v)-spend(a))
        for k in a['build']:v['queue'].append(dict(code=k,opens=s['tick']+PROJECTS[k][2]))
        g=a['gift']
        if g:
            v['stock'][GOODS.index(g[0])]-=4
            s['ship'].append(dict(src=i,dst=int(g[1])-1,good=g[0],arrive=s['tick']+2))
        if a['to']:s['post'].append(dict(src=i+1,to=a['to'],text=a['letter'],year=y))
        m.update(current=dict(year=y,goal=a['goal'],plan=a['plan'],choice=a['build'],start=copy(v['stock'])),
                 forecast=a['expect'][:],due=[],mail=[],alerts=[])
        if a['alarm']:m['alarms'].append(a['alarm'][:])

def step(s,quiet=False):
    if not s['active']:raise ValueError('waiting for council')
    t=s['tick']+1;q=(t-1)%4;y=1+(t-1)//4
    first=s['origin']+365*(y-1)+sum(LENGTHS[:q])+1
    snap=dict(tick=t,year=y,quarter=q,season=SEASONS[q],day=first,end=first+LENGTHS[q]-1,
              cargo=[],moves=[])
    if q==0:snap['cargo']=[dict(src=f['src']-1,dst=f['to']-1,kind='mail') for f in s['post']]
    for z in s['ship']:
        if z['arrive']==t:
            dst=s['people'][z['dst']]
            dst['city']['stock'][GOODS.index(z['good'])]+=4
            dst['mind']['contacts'][z['src']]+=1
            snap['cargo'].append(dict(z,kind='gift'))
    s['ship']=[z for z in s['ship'] if z['arrive']>t]
    for i,r in enumerate(s['people']):
        v=r['city'];m=r['mind'];l=v['levels']
        opened=[j['code'] for j in v['queue'] if j['opens']==t]
        v['queue']=[j for j in v['queue'] if j['opens']>t]
        for k in opened:
            l[k]+=1
            if k in GOODS:v['capacity'][GOODS.index(k)]+=2
        use=v['use'][:];use[2]+=2*(q==3)
        shocks=[]
        for idx,alert in enumerate((WEATHER.get(y),None if quiet else SPECIAL.get(t))):
            if not alert:continue
            who,j,n,label=alert
            if (who==q if idx==0 else who==i):
                extra=max(0,n-2*l['R'])
                shocks.append(dict(what=label,good=GOODS[j],extra=extra,avoided=n-extra))
                use[j]+=extra
        raw=[a+b-c for a,b,c in zip(v['stock'],v['capacity'],use)]
        v['stock']=[max(0,n) for n in raw]
        short=[max(0,-n) for n in raw];miss=sum(short)
        v['scarcity']+=int(miss>0);v['lost']+=miss
        v['health']=well(v,miss)
        v['population']+=round(v['population']*(v['health']-70)/10000)
        # Compare observed trajectory against the path to the declared endpoint.
        start=m['current']['start']
        drift=[round(now-(past+(target-past)*(q+1)/4),2) for now,past,target in zip(v['stock'],start,m['forecast'])]
        if shocks or miss or opened or max(map(abs,drift))>=4:
            m['alerts'].append(dict(t=t,opens=opened,miss=short,shocks=shocks,drift=drift))
        m['tracking']=dict(t=t,drift=drift,short=short)
        if q==3:
            delta=[a-b for a,b in zip(v['stock'],m['forecast'])]
            m['errors']=[round((a*(y-1)+b)/y,3) for a,b in zip(m['errors'],delta)]
            m['episodes'].append(dict(**m['current'],predicted=m['forecast'],observed=v['stock'][:],delta=delta))
            m['mail']=[f for f in s['post'] if f['to']==i+1]
            for f in m['mail']:m['contacts'][f['src']-1]+=1
            m['due']=[z for z in m['alarms'] if z[0]==y+1]
            m['alarms']=[z for z in m['alarms'] if z[0]>y+1]
            m['forecast']=None;m['current']=None
        snap['moves'].append(dict(city=copy(v),opened=opened,short=short,shocks=shocks,
                                  use=use,drift=drift,due=copy(m['due'])))
    if q==3:s['post']=[];s['active']=None
    s['tick']=t
    s['ledger'].append(dict(t=t,stamp=digest([s['people'],s['active'],s['ship'],s['post']])))
    return snap

def cycle(s,acts,quiet=False):
    begin(s,acts)
    return [step(s,quiet) for _ in range(4)]

def automatic(s,i,kind):
    p=packet(s,i);v=p['local'];cash=v['budget'];b=''
    # Buy productive capacity in order of projected end-of-year shortage.
    if kind=='supply':
        gaps=[a+4*(b-c)-2*(j==2) for j,(a,b,c) in enumerate(zip(v['stock'],v['capacity'],v['use']))]
        w=p['forecast']
        if w:gaps[GOODS.index(w['good'])]-=w['extra']
        for j in sorted(range(3),key=gaps.__getitem__):
            k=GOODS[j]
            if cash>=3 and gaps[j]<8 and v['levels'][k]<3:b+=k;cash-=3
    return dict(build=b,plan='',gift='',to=0,letter='',goal=kind,why=kind,alarm=[],expect=v['stock'][:])

def project(s,acts,i):
    a=copy(acts)
    for j in PEOPLE:
        if j!=i:a[j]['gift']=''
    return cycle(copy(s),a,True)[-1]['moves'][i]['city']['stock']

def compare(a,b):
    return round(len(set(a)&set(b))/len(set(a)|set(b)),4) if a or b else 1.0
