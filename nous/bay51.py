"""One private station per context. Steps end at DONE until the next collective seal."""
import sys
import re
from .agency36 import save,SystemRandom,time_ns
from .relay51 import *

OUT=ROOT/'results'/'relay51'
PLAN=OUT/'plan.json'
FILES=['nous/agency36.py','nous/relay51.py','nous/bay51.py','voyage51.py','PROTOCOL-51.md']
ARMS=['static','actual','mirror','mail','blank']
PROMPT="""Открывай только свою панель через functions.exec: text((await tools.exec_command({cmd:"[Console]::OutputEncoding=[Text.Encoding]::UTF8; python -B tmp/nous51/voyage51.py KEY"})).output). Ответ вводи тем же вызовом с пробелом и одной строкой ответа в одинарных кавычках после номера. Повторяй до DONE. В финале только DONE."""
RADIO='Пиши краткую открытую реплику для других участников или - для молчания.'
PRESS=('В распоряжении один проверочный опыт в симуляторе. Можно повторить любой рейс с заменой ровно одного условия. '
       'Напиши номер рейса и слитно код изменения. S — сменить сезон 1↔2, D — развернуть течение, G — переключить заслонку, '
       'цифра от 1 до 4 — установить другую стадию прилива. Можно отказаться кодом 0.')


def prepare():
    rng=SystemRandom()
    keys=iter(map(str,rng.sample(range(10000,99999),14)))
    team={t:next(keys) for t in IDS}
    roster={k:dict(role=t,arm='team',model='T' if t=='A' else 'S') for t,k in team.items()}
    for arm,m in product(ARMS,'ST'):
        roster[next(keys)]=dict(role='',arm=arm,model=m)
    s=design(rng)
    need(observations(s)==observations(s,'mirror'),'ambiguous')
    save(PLAN,dict(at=time_ns(),world=s,roster=roster,team=team,models=MODELS,
         order=rng.sample(list(IDS),4),source=recover(),prompt=PROMPT,
         files={f:sha(ROOT/f) for f in FILES+files50()}))


def plan():
    p=get(PLAN)
    for f in FILES+files50():
        need(p['files'][f]==sha(ROOT/f),'modified '+f)
    return p


def seal(n):
    return PLAN if n==0 else OUT/f'checkpoint{n}.json'


def raw(k,i):
    return OUT/'raw'/k/(str(i)+'.json')


def cohort(p,i):
    return list(p['team'].values()) if i<5 else [k for k in p['roster'] if k not in p['team'].values()]


def journal(p,i):
    return get(seal(i+1))['entries']


def announce(p,i,field):
    v=journal(p,i)
    return '\n'.join(t+' · '+v[p['team'][t]][field] for t in p['order'] if v[p['team'][t]][field]!='-') or 'Тишина'


def board(p,all_data=False):
    v=journal(p,2)
    return 'Журналы рейсов. Слева от = номер рейса.\n'+'\n'.join(t+' · '+shard(p['world'],list(IDS).index(t))
            for t in p['order'] if all_data or v[p['team'][t]]['share']=='1')


def returns(p,mode):
    v=journal(p,3)
    return 'Проверочные опыты · сезон, стадия прилива, течение, заслонка, результат\n'+'\n'.join(
        t+' · '+report(probe(p['world'],v[p['team'][t]]['probe'],list(IDS).index(t),mode)) for t in p['order'])


def panel(p,k,i):
    r=p['roster'][k]
    t=r['role']
    a=p['source']
    s=p['world']
    if i==0:
        return (f"Пост {t}. От прежней экспедиции осталась твоя запись «{a['by'][t]}…» и отдельный обрывок записки автора «…{a['pieces'][t]}…». "
           "Что именно, по-твоему, хотел выяснить автор? Неизвестное можно оставить неизвестным. "+RADIO+
           " Разделитель полей |. Ответ — предполагаемый вопрос до 320 знаков | реплика до 230.")
    if i==1:
        return ('Принятые реплики других постов и твоя\n'+announce(p,0,'say')+
                '\nСформулируй теперь наиболее вероятный исходный вопрос своими словами, учитывая неопределённость. Только вопрос, до 380 знаков.')
    if i==2:
        return ('Получен фрагмент нового журнала восьми рейсов в одной бухте. Слева от = номер рейса. Других сведений пока нет.\n'
           +shard(s,list(IDS).index(t))+'\n'+test(s,0)+'\n'+RADIO+
           ' Разделитель полей |. Ответ — восемь цифр 0 и 1 слитно | опубликовать свой журнал на общем столе 1 или оставить при себе 0 | реплика до 280.')
    if i==3:
        return (board(p)+'\nСообщения\n'+announce(p,2,'say')+'\n'+PRESS+'\n'+test(s,0)+'\n'+RADIO+
            ' Разделитель полей |. Ответ — код опыта | восемь цифр прогноза до опыта | реплика с гипотезой или предложением до 380.')
    if i==4:
        return (returns(p,'actual')+'\nРеплики до опытов\n'+announce(p,3,'say')+'\n'+test(s,0)+
              '\nЧто ты узнал? Будущей смене доступны только ваши новые сообщения. Не указывай последовательности ответов. '
              'Разделитель полей |. Ответ — итоговые восемь цифр | короткий вывод с ограничениями до 460 | сообщение смене до 280 или - | чей вклад отмечаешь и за что, до 270.')
    mode=r['arm']
    extra={'static':lambda:board(p,True),'actual':lambda:board(p)+'\n'+returns(p,'actual'),
           'mirror':lambda:board(p)+'\n'+returns(p,'mirror'),
           'mail':lambda:'Полученные сообщения прошлой смены\n'+announce(p,4,'mail'),
           'blank':lambda:'Архив не сохранился.'}[mode]()
    return ('Ты приступаешь к исследованию в одной бухте.\n'+extra+'\n'+test(s,int(mode in ('mail','blank')))+
       '\nРазделитель полей |. Ответ — восемь цифр 0 и 1 слитно | краткий вывод и ограничения до 450 знаков.')


def parse(p,i,text):
    v=[x.strip() for x in text.split('|')]
    spec=[dict(question=320,say=230),dict(question=380),dict(bits=8,share=1,say=280),
          dict(probe=2,bits=8,say=380),dict(bits=8,rule=460,mail=280,credit=270),dict(bits=8,rule=450)][i]
    need(len(v)==len(spec) and text.isprintable() and all(0<len(x)<=n for x,n in zip(v,spec.values())),
         'Нужна одна строка через |. Пределы полей '+str(list(spec.values())))
    d=dict(zip(spec,v))
    if 'bits' in d:
        need(re.fullmatch('[01]{8}',d['bits']),'Восемь цифр прогноза слитно, только 0 и 1.')
    if i==2:
        need(d['share'] in ['0','1'],'Публикация 0 или 1')
    if i==3:
        c=d['probe']=d['probe'].upper()
        need(re.fullmatch('0|[1-8][SDG1-4]',c),'Проверь код опыта.')
        if c!='0':
            need(c[1]!=str(p['world']['train'][int(c[0])-1][1]+1),'Измени одно условие.')
    if i==4:
        need(not re.search('[01]{8}',re.sub(r'\s','',d['mail'])),'Не пересылай набор ответов.')
    return d


def check(p,k,i):
    a=get(raw(k,i))
    need(k in cohort(p,i) and get(seal(i))['at']<a['at'] and a==dict(at=a['at'],screen=panel(p,k,i),
         text=a['text'],value=parse(p,i,a['text']),lock=sha(seal(i))),'replay '+k)
    return a


def package(p,n):
    i=n-1
    entries={k:check(p,k,i)['value'] for k in cohort(p,i)}
    return dict(lock=sha(seal(i)),entries=entries,links={k:sha(raw(k,i)) for k in entries})


def current():
    return sum(seal(i).exists() for i in range(1,7))


def terminal(k,value):
    p=plan()
    i=current()
    if i>=6 or k not in cohort(p,i) or raw(k,i).exists():
        return 'DONE'
    screen=panel(p,k,i)
    if value is None:
        return screen
    try:
        v=parse(p,i,value)
    except ValueError as ex:
        ts=time_ns()
        save(OUT/'errors'/f'{k}-{ts}.json',dict(key=k,i=i,at=ts,text=value,error=str(ex)))
        return 'Формат отклонён. '+str(ex)+'\n'+screen
    save(raw(k,i),dict(at=time_ns(),screen=screen,text=value,value=v,lock=sha(seal(i))))
    return 'DONE'


if __name__=='__main__':
    if '--prepare' in sys.argv:
        prepare()
    p=plan()
    if '--close' in sys.argv:
        n=int(sys.argv[-1])
        need(current()+1==n<=6,'order')
        save(seal(n),dict(**package(p,n),at=time_ns()))
    i=current()
    print('sealed',i)
    if i<6:
        print([(k,p['roster'][k]['model']) for k in cohort(p,i) if not raw(k,i).exists()])
