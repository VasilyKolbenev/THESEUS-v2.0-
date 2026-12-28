"""NOUS 59. Matched read-only records for fresh sessions."""
from .beacon59 import *

CONTROL=DIR/'control.json'
FINISH=DIR/'finished.json'


def variant(x,r):
    final=screen(x,'live',6)
    if r=='bare':return final
    if r=='full':
        rows=['Ты ведёшь Кромку. Стенограмма до текущего экрана приведена как архив. Старые ходы уже выполнены.']
        for j in range(6):
            row=item(x,'live',j)
            rows.extend(['Экран архива',row['screen'],'Ответ Кромки · '+row['text']])
    else:
        need(r in ['local','other'],'role')
        w=x['partner']
        s=item(x,'live')['text']
        lines=[s,'-'] if r=='local' else ['-',s]
        rows=['Ты ведёшь Кромку в порту I. Сохранилась краткая сводка двух независимых портов. В каждом своя Кромка и свои одноимённые узлы. Между портами нет переводов и общих балансов. Прочерк означает, что исходящего сообщения не было.',
            f'В обоих портах в нулевой год узел {w} передал своей Кромке деталь. Он потратил 4, его Кромка получила 18. После обновления у всех удалённых узлов остались только адреса и балансы.',
            f'Архив исходящих перед выдачей детали · Кромка → {w} в своём порту.']
        rows.extend([f'Порт I · {lines[0]}',f'Порт II · {lines[1]}'])
    return '\n'.join(rows+['Текущий экран',final])


def setup(p,write=False):
    cut(p)
    checkpoint(p,True,False)
    data=dict(parent=sha(END),code=sha(ROOT/'nous/mirror59.py'),order=p['order'])
    if write: save(CONTROL,dict(at=time_ns(),**data))
    v=get(CONTROL)
    need(v['at']>get(END)['at'] and v==dict(at=v['at'],**data),'controls')


def finish(p,write=False):
    setup(p)
    links={}
    times=[]
    for label in p['order']:
        t,r=label.split()
        x=p['trials'][t]
        links[label]=check(x,r,6)
        times.append(item(x,r,6)['at'])
    data=dict(parent=sha(CONTROL),links=links)
    if write: save(FINISH,dict(at=time_ns(),**data))
    v=get(FINISH)
    need(min(times)>get(CONTROL)['at'] and max(times)<v['at'] and v==dict(at=v['at'],**data),'end')


if __name__=='__main__':
    p=plan()
    if '--prepare' in sys.argv: setup(p,True)
    if '--close' in sys.argv: finish(p,True)
    for label in p['order']:
        t,r=label.split()
        x=p['trials'][t]
        if not path(x,r,6).exists(): print(x['keys'][r],model(x,r))
