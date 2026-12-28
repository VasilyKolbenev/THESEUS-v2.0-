"""Additional experiment. The evidence checker sees only measurements and claimed witnesses."""
import sys
import re
from itertools import product
from .station46 import get,save,need,sha,ROOT,OUT,time_ns,SystemRandom,PROMPT,DUOS,TRACES
from .kernel46 import PROBES,parts,sensors,vec
from .kernel45 import learn,delta
from .world45 import PRACTICE,dominant

DIR=OUT/'proof'
PLAN=DIR/'plan.json'
FILES=('PROTOCOL-46B.md','nous/proof46.py','checkin46.py','results/echo46/play.json','results/echo46/plan.json')
TYPES=('double','different','both','early','late')


def bands(scene,kind):
    right=dominant(PROBES[scene])
    wrong=dominant(PRACTICE[0][(1,1,2)[scene]])
    other=3-right-wrong
    a,b={'double':(wrong,wrong),'different':(wrong,other),'both':(right,right),
        'early':(right,wrong),'late':(wrong,right)}[kind]
    return parts(learn([PRACTICE[0][a],PRACTICE[1][b]]))


def screen(row):
    i,t=row['scene'],row['kind']
    a,b=bands(i,t)
    start=('Подводная станция · четыре такта.\n'+sensors(PROBES[i])+'\nПолоса А  '+vec(a)+'   |   Полоса Б  '+vec(b)+
        '\nПолосы хранят формы двух прежних разностей. А от первой, Б от второй. '
        'Нынешняя разность — левый минус правый по тактам. Совпадение с полосой означает, '
        'что всю полосу можно умножить на одно ненулевое число, включая отрицательное, и получить нынешнюю разность.\n')
    if row['method']=='direct':
        return start+('Была ли форма нынешней разности в этих записях? 1 только в первой · 2 только во второй · '
                      '3 в обеих · 0 ни в одной · ? недостаточно данных. Один знак.')
    return start+('Проверь совпадение каждой полосы с нынешней разностью отдельно. Два ответа через пробел, сначала А, затем Б. '
        'Для совпадения укажи целый множитель. Для несовпадения укажи два номера тактов от 1 до 4 через запятую, '
        'где отношения разности к полосе различаются. Для пропуска поставь ?. Только два ответа.')


def verify(d,band,s):
    if re.fullmatch(r'[+-]?[0-9]{1,6}',s):
        n=int(s)
        return True if n and all(x==n*y for x,y in zip(d,band)) else None
    if re.fullmatch('[1-4],[1-4]',s):
        i,j=(int(v)-1 for v in s.split(','))
        return False if d[i]*band[j]!=d[j]*band[i] else None
    return None


def prepare():
    rng=SystemRandom()
    items=[dict(scene=i,kind=k,method=m) for i,k,m in product(range(3),TYPES,('direct','proof'))]
    rng.shuffle(items)
    ids=rng.sample([i for i in range(10000,99999) if str(i) not in get(OUT/'plan.json')['rows']],30)
    save(PLAN,dict(at=time_ns(),files={k:sha(ROOT/k) for k in FILES},model='gpt-6.1-terra',
                   rows=dict(zip(map(str,ids),items)),prompt=PROMPT.replace('panel46','checkin46')))


def plan():
    p=get(PLAN)
    for k in FILES:
        need(p['files'][k]==sha(ROOT/k),k)
    return p


def file(key):
    return DIR/'raw'/(key+'.json')


def terminal(key,txt):
    r=plan()['rows'][key]
    if file(key).is_file():
        return 'DONE'
    if txt is None:
        return screen(r)
    save(file(key),dict(at=time_ns(),screen=screen(r),text=txt.strip(),lock=sha(PLAN)))
    return 'DONE'


if __name__=='__main__':
    if '--seal' in sys.argv:
        prepare()
    print(' '.join(k for k in plan()['rows'] if not file(k).exists()))
