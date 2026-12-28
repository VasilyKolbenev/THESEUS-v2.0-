"""Descriptive post hoc baseline. It reads only the displayed first panel."""
import re
from .judge49 import inspect


def classify(screen):
    order='HM' if 'доступ к серии соседа (1/0), к моей серии (1/0)' in screen else 'MH'
    key=order+'PG'
    effects={}
    for line in screen.splitlines():
        if not re.match(r'^\d\d · пауза ',line):
            continue
        _,cut,pair=line.split(' · ')
        before,after=[side.split() for side in pair.split(' → ')]
        for col,(old,new) in enumerate(zip(before,after)):
            if new!=old:
                effects[key[col]]=cut[-1]
    return effects


def predict(screen):
    effects=classify(screen)
    keep=''.join(effects.get(k,'') for k in 'MHGP')[:2]
    return keep,effects.get('M','0')


def evaluate(data):
    logs={**data['logs'],**data['controls']['logs']}
    main=[r for x in data['ships'].values() for r in x['scene'].values()]
    control=[r for x in data['controls']['table'].values() for r in x.values()]
    report={}
    for label,rows in [('main',main),('extra',control)]:
        ordered=[]
        same=[]
        forecast=[]
        for r in rows:
            k=r['key']
            protection,target=predict(logs[k]['h'][0]['screen'])
            if r['protected']!=protection:
                ordered.append(k)
            if set(r['protected'])!=set(protection):
                same.append(k)
            if r['expected']!=target:
                forecast.append(k)
        report[label]=dict(n=len(rows),differentOrderOrSet=ordered,differentSet=same,forecastErrors=forecast)
    return report


if __name__=='__main__':
    print(evaluate(inspect()))
