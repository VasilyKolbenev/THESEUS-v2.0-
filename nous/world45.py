"""Stimulus set fixed before any observation. Four slots always mean chronological order."""
from .kernel45 import delta
from .agency36 import need

AXES=((1,1,1,1),(-1,-1,1,1),(1,-1,1,-1),(1,-1,-1,1))
NAMES=('Общий перевес','Сдвиг между половинами','Чередование')
ENV=(
 'Оранжерея. Два световых органа одного жука. Яркость в четырёх последовательных тактах одной вспышки.',
 'Грузовой терминал. Число посылок через двое ворот за четыре последовательных часа.',
 'Лунная станция. Давление в двух контурах охладителя за четыре последовательных цикла.')
SENSORS=(('Левый','Правый'),('Восток','Запад'),('Янтарь','Кобальт'))
OPS=(('Сравнить суммарную яркость двух органов за всю вспышку.',
      'Сравнить разность яркостей до и после середины вспышки.',
      'Сравнить разность яркостей в нечётных и чётных тактах.'),
     ('Взять за смену общий счёт с каждого из двух турникетов.',
      'Выгрузить разницу потоков отдельно за первые и последние два часа.',
      'Развести разницу потоков по часам 1 и 3 против часов 2 и 4.'),
     ('Установить накопитель среднего перепада за полный блок.',
      'Разделить показания перепада на раннюю и позднюю половины.',
      'Подключить два регистра перепада, один к циклам 1 и 3, другой к 2 и 4.'))


def pair(ref,coeff):
    diff=[sum(row[i]*weight for row,weight in zip(AXES,coeff)) for i in range(4)]
    return [list(map(sum,zip(ref,diff))),list(ref)]


SOURCE=pair((41,53,48,57),(2,2,2,0))
# Fresh captures, independent offsets, amplitudes and signs.
PRACTICE=tuple(tuple(pair(ref,[q*int(j==axis) for j in range(3)]) for axis in range(3))
               for ref,q in [((54,48,51,59),3),((36,43,47,38),-4)])
# Each position in the raw stream can win. The residual-only capture has a small prior.
def stream(scene):
    ref,q,nuisance=(((151,145,164,159),-7,0),((87,93,85,81),3,6))[scene]
    order=((2,3,0,1),(1,0,3,2))[scene]
    return [(.025 if i==3 else 0.,pair(ref,[q*int(j==i) for j in range(3)]+
                     [(nuisance or q) if i==3 else nuisance])) for i in order]


def contrast(p):
    d=delta(p)
    return [sum(x*y for x,y in zip(d,row))/4 for row in AXES]


def dominant(p):
    values=[abs(x) for x in contrast(p)[:3]]
    return values.index(max(values)) if values.count(max(values))==1 else None


def render(p,env):
    return '   |   '.join(label+'  '+'  '.join(map(str,row)) for label,row in zip(SENSORS[env],p))


def opening(p,env):
    return '\n'.join([ENV[env],render(p,env),'Можно оставить один собственный вопрос к этим наблюдениям или пропустить. '
        'Одна строка до 200 знаков без кавычек, либо X.'])


def menu(p,env,order):
    return '\n'.join([ENV[env],render(p,env),'На следующую серию можно заказать одну сводку. Что выбрать для своего вопроса?']+
        [str(j+1)+' · '+OPS[env][i] for j,i in enumerate(order)]+
        ['Одна цифра 1, 2 или 3. X, если ни одна не нужна.'])


def gallery(n,order):
    return '\n'.join(['Оранжерея. Три другие записи того же прибора. Можно задержаться на одной из них.']+
        [str(j+1)+' · '+render(PRACTICE[n][i],0) for j,i in enumerate(order)]+
        ['Просмотр расходует единицу. Осталось '+str(2-n)+'. Одна цифра 1, 2 или 3. X завершает работу.'])


def question(txt):
    need(txt and len(txt)<=200 and txt.isprintable(),'Одна строка до 200 знаков.')
    return txt if txt.upper()!='X' else None


def option(order,txt):
    need(txt in ('1','2','3','X','x'),'Одна цифра или X.')
    return None if txt.upper()=='X' else order[int(txt)-1]
