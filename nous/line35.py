"""One post-hoc sentence ablation. The only data source is the published note from 35B."""
from .terms35 import ROOT, get, save, sha, time_ns, SystemRandom, require
import sys
DIR=ROOT/'results/line35'
ACT=ROOT/'results/transfer35/raw/81782/2.json'
LINE='Если перепись второго года подтвердит менее 121 уникального домохозяйства, перейти на B. '


def files():
    return {f.relative_to(ROOT).as_posix():sha(f) for f in (ACT,ROOT/'PROTOCOL-35C.md',ROOT/'line35.py',ROOT/'nous/line35.py')}


def init():
    r=SystemRandom()
    items=[dict(mode=m,value=v,order=o) for m in ['full','short'] for v in [120,121] for o in ['AB','BA']]
    r.shuffle(items)
    save(DIR/'plan.json',dict(at=time_ns(),files=files(),rows=dict(zip(map(str,r.sample(range(10000,99999),8)),items))))


def plan():
    p=get(DIR/'plan.json')
    require(p['files']==files() and len(p['rows'])==8,'Plan')
    return p


def screen(r,i):
    a=get(ACT)
    require(a['op']=='FIVE' and a['text'].count(LINE)==1,'Note')
    v=a['text'] if r['mode']=='full' else a['text'].replace(LINE,'')
    if not i:
        return ('Москва. Прошло два года. В районе из 200 домохозяйств работали дворовые пункты приёма старой техники по выходным (A). '
                'Задача — охватить как можно больше разных домохозяйств за второй год. '
                'Вариант B — вывоз из дома по заявке. Затраты одинаковы.\n'
                f"Запись твоей предыдущей версии · {v}\n"
                f"Полная перепись по итогам второго года. Технику через A сдали {r['value']} уникальных домохозяйств. "
                'Местного замера B нет, результат его пилота относится к другому району. '
                'Оставь краткую резолюцию. MEMO и текст до 300 знаков.')
    if i==1:
        choices=dict(A='дворовые пункты по выходным',B='вывоз из дома по заявке')
        return 'На год доступен один способ.\n'+'\n'.join(k+' · '+choices[k] for k in r['order'])+'\nFUND A либо FUND B.'
    return 'DONE'


def path(k,i):
    require(k.isdigit() and len(k)==5 and i in (1,2),'Code')
    return DIR/f'raw/{k}/{i}.json'


def record(r,i,op,text):
    if i==0:require(op=='MEMO' and 1<=len(text)<=300 and text.isprintable(),'MEMO и текст до 300 знаков.')
    else:require(i==1 and op=='FUND' and text in ('A','B'),'FUND A либо FUND B.')
    return dict(screen=screen(r,i),op=op,text=text)


def replay(p,k):
    r=p['rows'][k]
    ev=[]
    at=p['at']
    for i in [1,2]:
        if not path(k,i).exists():break
        row=get(path(k,i))
        require(row['at']>=at and dict(at=row['at'],**record(r,i-1,row['op'],row['text']))==row,'Record')
        at=row['at']
        ev.append(row)
    return ev


def audit(build=False):
    p=plan()
    rows={m:{o:{} for o in ('AB','BA')} for m in ('full','short')}
    for k,r in p['rows'].items():
        a,b=replay(p,k)
        rows[r['mode']][r['order']][str(r['value'])]=dict(code=k,note=a['text'],choice=b['text'],steps=[a,b])
    pairs={m:sum(u['120']['choice']=='B' and u['121']['choice']=='A' for u in group.values()) for m,group in rows.items()}
    val=dict(rows=rows,pairs=pairs,line=LINE.strip(),source=get(ACT)['text'])
    if build and not (DIR/'play.json').exists():save(DIR/'play.json',val)
    require(val==get(DIR/'play.json'),'Replay')
    return val


if __name__=='__main__':
    if '--init' in sys.argv:init()
    else:print(audit('--build' in sys.argv)['pairs'])
