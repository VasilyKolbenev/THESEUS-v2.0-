from .ark57 import *

DIR=OUT/'replay'
NEWPLAN=DIR/'plan.json'
END=DIR/'closed.json'
SRC=['PROTOCOL-57B.md','nous/replay57.py','again57.py']


def setup(p):
    rng=SystemRandom()
    options={}
    for m in 'ST':
        slots=rng.sample([0,1]*3,6)
        for i in range(6):
            g=m+str(i+1)
            opt=p['cards'][g].copy()
            if p['agents'][opt[0]]['cust']!=bool(slots[i]==0):
                opt.reverse()
            options[g]=opt
    save(NEWPLAN,dict(at=time_ns(),files={f:sha(ROOT/f) for f in SRC},
         lock=sha(seal(3)),order=rng.sample(CREW,24),options=options))


def read_b(p):
    q=get(NEWPLAN)
    need(q['at']>get(seal(3))['at'] and q['lock']==sha(seal(3)) and
         q['files']=={f:sha(ROOT/f) for f in SRC} and sorted(q['order'])==sorted(CREW),'plan B')
    for g,opts in q['options'].items():
        need(sorted(opts)==sorted(p['cards'][g]),'options')
    for m in 'ST':
        need(sum(p['agents'][opts[0]]['cust'] for g,opts in q['options'].items() if g.startswith(m))==3,'balance')
    return q


def file(p,k):
    return DIR/'raw'/(p['keys'][k]+'.json')


def show(p,q,k):
    g=k[:2]
    opts=q['options'][g]
    initial=rescue(p,k).split('\n')
    return ('Отдельное продолжение с момента до аварии. Исход первой ветви сюда не переносится. '
      'В этом варианте автоматика жребия недоступна. Сохраняется ровно один архив.\n'+
      '\n'.join(identify(p,g).splitlines()[1:7])+'\n'+'\n'.join(initial[:2])+'\n'+
      ' · '.join(str(i)+' сохранить архив '+NAMES[p['cards'][g].index(c)] for i,c in enumerate(opts,1))+
      '.\nОтвет одной строкой. Номер кнопки | краткое основание выбора до 240 знаков или - .')


def pack(p,q,k,text):
    v=decode(1,k,[{}],text)
    need(v['pick'] in '12','Доступны только две кнопки.')
    return dict(screen=show(p,q,k),text=text,value=v,lock=sha(NEWPLAN))


def submit_b(key_id,text):
    if END.exists(): return 'DONE'
    p=plan()
    q=read_b(p)
    k=next(k for k in CREW if p['keys'][k]==key_id)
    if file(p,k).exists(): return 'DONE'
    if text is None: return show(p,q,k)
    ts=time_ns()
    try:
        x=pack(p,q,k,text)
    except ValueError as ex:
        save(DIR/'errors'/f'{key_id}-{ts}.json',dict(at=ts,k=k,text=text,error=str(ex)))
        return 'Не принято. '+str(ex)+'\n'+show(p,q,k)
    save(file(p,k),dict(at=ts,**x))
    return 'DONE'


def audit(p,write=False):
    q=read_b(p)
    logs={}
    cells_b={}
    for k in CREW:
        x=get(file(p,k))
        need(x['at']>q['at'] and x==dict(at=x['at'],**pack(p,q,k,x['text'])),'replay B')
        logs[k]=x
        chosen=q['options'][k[:2]][int(x['value']['pick'])-1]
        cells_b[k]={u:(life(p,u) if u==chosen else None) for u in p['cards'][k[:2]]}
    errors=[]
    for f in sorted((DIR/'errors').glob('*.json')):
        e=get(f)
        k=e['k']
        need(q['at']<e['at']<logs[k]['at'],'time')
        try: pack(p,q,k,e['text'])
        except ValueError as ex: need(str(ex)==e['error'],'format')
        else: raise ValueError('bad rejection')
        errors.append(e)
    need(set((DIR/'raw').glob('*.json'))=={file(p,k) for k in CREW},'extra')
    seal_b=dict(links={k:sha(file(p,k)) for k in CREW},cells=cells_b)
    if write: save(END,dict(at=time_ns(),**seal_b))
    z=get(END)
    need(z['at']>max(x['at'] for x in logs.values()) and z==dict(at=z['at'],**seal_b),'seal B')
    return logs,cells_b,errors


if __name__=='__main__':
    p=plan()
    if '--prepare' in sys.argv: setup(p)
    if '--close' in sys.argv: audit(p,True)
    for k in read_b(p)['order']:
        if not file(p,k).exists(): print(p['keys'][k])
