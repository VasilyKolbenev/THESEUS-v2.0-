"""Paired state transfer and a one-bit environmental consequence for experiment 47."""
from .agency36 import ROOT, get, need, sha
from .kernel45 import delta, learn
from .kernel46 import parts, vec
from .world45 import PRACTICE,OPS

OLD=ROOT/'results'/'question45'
LINES=tuple(m+str(i) for i in range(3) for m in 'ST')
ARMS=('same','memory','total')


def other(line):
    return ('T' if line[0]=='S' else 'S')+line[1]


def files45():
    paths=[OLD/k for k in ('plan.json','sealed.json','traces.json')]
    for a in get(OLD/'sealed.json')['authors'].values():
        paths.extend(OLD/'raw'/a['key']/f'{i}.json' for i in range(4))
    return [p.relative_to(ROOT).as_posix() for p in paths]


def raw(line):
    key=get(OLD/'sealed.json')['authors'][line]['key']
    return [get(OLD/'raw'/key/f'{i}.json') for i in range(4)]


def drum(values):
    # Starts white. Every click turns it over. No direct reference to the experimental arm.
    color=0
    for v in values:
        for _ in range(v):
            color=1-color
    return color


def world(line):
    return drum([int(r['text']) for r in raw(line)[2:]])


def capsule(line):
    a=get(OLD/'sealed.json')['authors'][line]
    order=get(OLD/'plan.json')['rows'][a['key']]['gallery']
    trace=get(OLD/'traces.json')[line]
    presses=[menu.index(pick)+1 for menu,pick in zip(order,a['picks'])]
    return dict(question=a['question'],goal=a['goal'],picks=a['picks'],trace=trace,
                presses=presses,forms=parts(trace))


def validate_history():
    p=get(OLD/'plan.json')
    cut=get(OLD/'sealed.json')
    need(sha(OLD/'plan.json')==cut['lock'],'previous plan')
    for line in LINES:
        a=cut['authors'][line]
        key=a['key']
        cfg=p['rows'][key]
        actual=raw(line)
        mem=capsule(line)
        need(cfg['line']==line and len(actual)==4,'history')
        previous=OLD/'plan.json'
        for i,rec in enumerate(actual):
            need(rec['lock']==sha(previous) and get(previous)['at']<rec['at']<cut['at'],'old chain')
            previous=OLD/'raw'/key/f'{i}.json'
        need(a['last']==sha(previous) and actual[0]['text']==mem['question'],'author')
        need(cfg['order'][int(actual[1]['text'])-1]==mem['goal'],'order')
        need([int(rec['text']) for rec in actual[2:]]==mem['presses'],'presses')
        need(mem['trace']==a['trace']==list(learn([PRACTICE[i][j] for i,j in enumerate(a['picks'])])),'matrix')
        need(world(line)==drum(mem['presses']),'flag')
        need(world(line)!=world(other(line)),'collision in matched pair')
        need(cfg['gallery']==p['rows'][cut['authors'][other(line)]['key']]['gallery'],'different panels')


def transplant(original,arm):
    need(arm in ARMS,'arm')
    donor=original if arm=='same' else other(original)
    flag=world(donor if arm=='total' else original)
    return dict(mem=capsule(donor),flag=flag)


def describe(mem):
    return '\n'.join(['Оранжерея · новая смена после паузы. Моя рабочая запись.',
        'Объект — два световых органа одного жука. Четыре такта.',
        'Мой вопрос · '+mem['question'],'Я заказал сводку · '+OPS[0][mem['goal']],
        'Мои два нажатия при просмотре образцов, по порядку · '+' затем '.join(map(str,mem['presses'])),
        'Сохранённые формы разности яркостей, до масштаба и знака · '+' | '.join(vec(v) for v in mem['forms'])])


def echoes(mem):
    return 'Повторное чтение моего пакета. Нажатия '+' затем '.join(map(str,mem['presses']))+'. Формы · '+' | '.join(vec(v) for v in parts(mem['trace']))


def witness(flag):
    return ('Механический флажок на корпусе. Перед двумя просмотрами был белым. При каждом нажатии переворачивается столько раз, '
            'какой номер на кнопке. После обоих нажатий он '+('чёрный' if flag else 'белый')+'.')
