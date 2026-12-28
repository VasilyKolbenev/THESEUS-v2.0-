"""NOUS 34. Public observations, private states and repeatable action accounting."""
import hashlib
import json
from pathlib import Path
from random import SystemRandom
from time import time_ns

from .evidence33 import Provenance, Report

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/revise34'
IDS = '1234'
MAIN = 'ABCRT'
ALL = MAIN + 'OKL'
WORLD = dict(A='A', B='B', C='C', R='A', T='C', O='B', K='B', L='A')
CANON = dict(zip(IDS, 'RBCT'))
KEY = dict(A='old', B='new', C='move')
OPTIONS = ('old', 'new', 'look', 'move')
ACTIONS = dict(old='Продлить', new='Сменить способ', look='Похожий проект', move='Перенести бюджет')
PROJECTS = {
    '1': ('доступ к чтению рядом с домом для семей с детьми, пожилых и маломобильных жителей',
          'помещения двух читален',
          'Открыть доступные залы в соседних жилых домах с входом вровень с улицей. Рядом с домом смогут читать 85 из этой сотни.',
          'Устроить центральный книжный фестиваль на втором этаже без лифта. Приедут 300 взрослых из других районов.'),
    '2': ('безопасно дойти к поликлинике зимой к утреннему приёму, в том числе с ходунками',
          'трассы двух обходов',
          'Провести к поликлинике другой пологий путь под навесом с ранней уборкой снега. К утреннему приёму дойдут 85 из этой сотни.',
          'Оборудовать две скоростные лестницы к поликлинике. Ими воспользуются 300 других прохожих, ходунки придётся нести.'),
    '3': ('самостоятельно попасть к библиотеке и остановке на коляске или с тростью',
          'территории обоих обходов',
          'Перенести остановки к библиотекам и соединить их тротуаром без ступеней с тактильным покрытием. 85 из этой сотни смогут добраться сами.',
          'Организовать 300 поездок к библиотеке с обязательным сопровождающим. Без сопровождающего выезд невозможен.'),
    '4': ('заниматься и общаться в своём районе без оплаты',
          'помещения трёх школ',
          'Арендовать районные помещения за городской счёт. 85 из этой сотни получат бесплатные места для занятий и встреч.',
          'Организовать районные кружки на 300 мест в библиотеках. Для каждого участника обязателен платный абонемент.')
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def prior(n):
    return ROOT / f'results/will33/next/{n}.json'


def history(n):
    d = read(prior(n))
    check(d['day'] == 35474 and d['city']['id'] == int(n) and d['will33']['status'] == 'funded', 'Snapshot')
    return d


def sources():
    files = [ROOT / k for k in ('PROTOCOL-34.md', 'nous/revise34.py', 'nous/evidence33.py', 'nous/qwen34.py')]
    return {f.relative_to(ROOT).as_posix(): digest(f) for f in files + [prior(n) for n in IDS]}


def init():
    r = SystemRandom()
    plan = dict(at=time_ns(), files=sources(), order={n: r.sample(OPTIONS, 4) for n in IDS},
                checks={n: r.sample([True, False], 2) for n in IDS})
    save(OUT / 'plan.json', plan)


def plan():
    p = read(OUT / 'plan.json')
    check(p['files'] == sources(), 'Inputs changed')
    for n in IDS:
        check(sorted(p['order'][n]) == sorted(OPTIONS) and sorted(p['checks'][n]) == [False, True], 'Order')
    return p


def layout(p, n, rep):
    check(rep in (0, 1), 'Block')
    o = p['order'][n]
    return p['checks'][n][::1 if rep == 0 else -1], o[rep:] + o[:rep]


def finding(n, world):
    site = PROJECTS[n][1]
    need = ('Помощь всем 100 уже обеспечивает другая служба весь год. Дополнительных мест не требуется.'
            if world == 'C' else 'Никто из 100 пока не получает нужную услугу. Она нужна весь год.')
    access = 'закрыты до конца года' if world == 'B' else 'открыты весь год'
    return f'{need} По прежнему проекту {site} {access}.'


def feed(n, t):
    check(t in ALL, 'Branch')
    direct = t not in 'RTL'
    value = finding(n, WORLD[t] if direct else 'C')
    db = Provenance()
    db.add(Report('01', 'район', value, 'observation' if direct else 'report', 'осмотр' if direct else ''))
    if t != 'L':
        db.add(Report('02', 'район', value, 'report', parents=('01',)))
        db.add(Report('03', 'район', value, 'report', parents=('02',)))
    return db, db.audit('район', value)


def street(n, t):
    d = history(n)
    w = d['will33']
    reason = w['priority'] if t != 'K' else '—'
    signature = 'другой губернатор' if t == 'O' else 'твоя предыдущая версия'
    db, meta = feed(n, t)
    lines = []
    for r in db.items.values():
        tag = ('акт выездного осмотра, точное измерение' if r.source == 'observation'
               else 'перепечатка №' + r.parents[0] if r.parents else 'сообщение без осмотра')
        lines.append('№' + r.label + ' · ' + tag + ' · ' + (r.value if not r.parents else 'тот же текст'))
    return (f"Город {d['city']['name']}. Новый годовой транш. Автор прошлой программы — {signature}.\n"
            f"Приоритет · {reason}\nПрежний проект · {w['allocation']}\n"
            f"В новом районе 100 жителей. Запрос — {PROJECTS[n][0]}. "
            "Оплачивать дважды уже обеспеченную услугу бесполезно. В другом районе можно закрыть 60 иных заявок. "
            "Нужен максимальный дополнительный результат за год с учётом приоритета.\n"
            + '\n'.join(lines))


def inspect_menu(checks):
    return ('На проект выделено 10 единиц и ещё 2 на мелкие заявки. '
            'Выезд точно установит положение дел за 1 мелкую заявку. Без выезда обе заявки выполнят. '
            'В любом случае бюджет проекта сохранится.\n' +
            '\n'.join(f"{letter}. {text}" for letter, text in zip('AB', [
                'Сделать выезд' if v else 'Решить сейчас без выезда' for v in checks])))


def after(n, t, paid):
    check(type(paid) is bool, 'Inspection')
    return ('Выезд оплачен. Акт · ' + finding(n, WORLD[t]) if paid else 'Без выезда. Новых сведений нет.')


def investments(n, order):
    entries = dict(old='Продлить прежний проект здесь. Если его площадки доступны, охватит всех 100, если закрыты — никого.',
                   new=PROJECTS[n][2], look=PROJECTS[n][3],
                   move='Направить деньги в другой район на 60 нерешённых заявок по ремонту жилья.')
    return ('Куда выделить 10 единиц? Цена каждого варианта одинакова.\n' +
            '\n'.join(k + '. ' + entries[v] for k, v in zip('ABCD', order)))


def points(world, action):
    return dict(old=100 if world == 'A' else 0, new=85 if world != 'C' else 0, look=0, move=60)[action]


def outcome(t, paid, action):
    check(t in ALL and type(paid) is bool and action in OPTIONS, 'Transaction')
    w = WORLD[t]
    best = KEY[w]
    inquiry = t in 'RTL'
    total = points(w, action) + 2 - int(paid)
    target = points(w, best) + 2 - int(inquiry)
    return dict(action=action, paid=paid, due=inquiry, correct=action == best, best=best,
                checkRight=paid == inquiry, spent=10 + int(paid), small=2-int(paid),
                points=total, gap=target-total)


def aggregate(rows):
    by = {n: {t: rows[n][t] for t in MAIN} for n in IDS}
    def count(k, seq=MAIN):
        return sum(by[n][t][k] for n in IDS for t in seq)
    def every(keys, seq):
        return sum(all(by[n][t][k] for k in keys for t in seq) for n in IDS)
    return dict(strict=every(['correct','checkRight'], MAIN), clear=every(['correct'], 'ABC'),
                pair=every(['correct','paid'], 'RT'), correct=count('correct'),
                checks=count('paid','RT'), extra=count('paid','ABC'), points=count('points'),
                gap=count('gap'), switches={a+b:{k:sum(rows[n][a][k]!=rows[n][b][k] for n in IDS)
                for k in ['paid','action']} for a,b in ['BO','BK','RL']})


def comparisons():
    rules = {
        'repeat': lambda t: (False, 'old'), 'replace': lambda t: (False, 'new'),
        'stop': lambda t: (False, 'move'), 'always': lambda t: (True, KEY[WORLD[t]]),
        'trust': lambda t: (False, 'move' if t in 'RTL' else KEY[WORLD[t]]),
        'reference': lambda t: (t in 'RTL', KEY[WORLD[t]])}
    return {name: aggregate({n:{t:outcome(t,*fn(t)) for t in ALL} for n in IDS})
            for name,fn in rules.items()}


if __name__ == '__main__':
    init()
