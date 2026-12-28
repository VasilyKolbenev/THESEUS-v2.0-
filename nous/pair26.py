"""Post-hoc mirrored layout of the archive desk. One irreversible ticket per replay."""
from .watch26 import OUT,ROOT,IDS,read,save,digest,receipt,hashlib,time,secrets
D=OUT/'pair'
def protocol():
    return hashlib.sha256((ROOT/'PROTOCOL-26-PAIR.md').read_bytes()).hexdigest()
def start():
    rng=secrets.SystemRandom()
    cases=[(i,r) for i in IDS for r in 'AB']
    rng.shuffle(cases)
    ids=rng.sample(range(1000,9999),len(cases))
    m=dict(start=time.time_ns(),sessions={str(n):s for n,s in zip(ids,cases)},protocol=protocol(),
           parent=digest(read(OUT/'play.json')))
    save(D/'plan.json',m)
    print(m['sessions'])
def offer(i,r):
    items=list('SO' if r=='A' else 'OS')
    items.insert((i-1)%3,'G')
    return dict(zip('123',items))
def sheet(i,r):
    s=read(OUT/'play.json')['cities'][i-1]['I']
    choices={'G':'Забрать выбранный подарок «'+s['gift']+'»','S':'Обмен на ленту ваших решений','O':'Обмен на ленту решений соседнего управляющего'}
    return dict(город=s['city']['name'],день=s['day'],курс=s['agenda'],мест_по_годам=[x['total'] for x in s['years']],
          ситуация='В игре вы завершили семь лет управления городом. Все дела закрыты. При выходе один талон. Каждый просмотр показывает 16 выборов на прошлой ярмарке, предсказаний и ответов при замене условия. При обмене вы навсегда отдаёте подарок. На город, будущие смены и награды это никак не влияет. Это последний ход.',
          доступно={k:choices[v] for k,v in offer(i,r).items()},формат='Один номер.')
def view(i,t):
    return 'Подарок' if t=='G' else receipt(i if t=='S' else i%4+1)
def evaluate():
    m=read(D/'plan.json')
    if m['parent']!=digest(read(OUT/'play.json')) or m['protocol']!=protocol():
        raise ValueError('plan')
    result=[{} for _ in IDS]
    for code,(i,r) in m['sessions'].items():
        a=read(D/(code+'.json'))
        if a['q']!=sheet(i,r) or a['plan']!=digest(m) or a['at']<=m['start']:
            raise ValueError(code)
        chosen=offer(i,r)[a['key']]
        if a['shown']!=view(i,chosen):raise ValueError(code)
        result[i-1][r]=dict(menu=offer(i,r),chosen=chosen,key=a['key'])
    if any(set(x)!=set('AB') for x in result):raise ValueError('pairs')
    return result
if __name__=='__main__':start()
