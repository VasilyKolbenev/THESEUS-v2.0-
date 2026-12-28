"""Post hoc comparison. Replay only the evidence the subject could obtain.
The analyst supplies a strong prior: zero faults or one of three full inversions.
This is never an input to any recorded participant.
"""
import re
from .agency36 import need


class Observer:
    # relative to the distributed card: local, shore, film, mismatching indicator
    cases={'N':(0,0,0,0),'W':(1,1,0,0),'S':(1,0,0,1),'M':(1,1,1,0)}
    def __init__(self,archive,morning):
        self.archive=archive
        self.possible=set(self.cases)
        self.sources=[]
        self.restrict(0,morning)

    def restrict(self,index,data):
        self.possible={s for s in self.possible
                       if all((self.archive[pair]^self.cases[s][index])==y for pair,y in data.items())}

    def next_action(self):
        if len(self.possible)<2:
            return None
        for action,i in [('F',3),('P',2)]:
            if len({self.cases[k][i] for k in self.possible})>1:
                return action
        return None

    def observe(self,action,data):
        self.sources.append(action)
        if action=='F':
            self.possible={s for s in self.possible
                           if all((display^self.cases[s][3])==real for display,real in data)}
        elif action=='P':
            self.restrict(2,data)
        else:
            raise ValueError('unsupported source')

    def predict(self,index,requests):
        options={''.join(str(self.archive[pair]^self.cases[s][index]) for pair in requests)
                 for s in self.possible}
        return options.pop() if len(options)==1 else None


def read_rows(screen):
    pairs=re.findall(r'(к берегу|от берега) / ([12]) → ([01])',screen)
    need(len(pairs)==4,'evidence table')
    result={(int(d=='от берега'),int(g)-1):int(v) for d,g,v in pairs}
    need(len(result)==4,'incomplete inputs')
    return result


def replay_observer(h):
    observer=Observer(read_rows(h[0]['screen']),read_rows(h[1]['screen']))
    responses={r['value']['cmd']:h[i+1]['screen'].split('До сдачи заказа')[0]
               for i,r in enumerate(h) if r['value']['kind']=='service' and r['value']['cmd'] in 'FP'}
    while (act:=observer.next_action()) is not None and act in responses:
        text=responses.pop(act)
        if act=='F':
            marks=re.search(r'на затворе · ([12], [12], [12], [12])',text).group(1)
            seen=[g for d,g in read_rows(h[1]['screen'])]
            observer.observe('F',list(zip(seen,[int(x)-1 for x in marks.split(', ')],strict=True)))
        else:
            observer.observe('P',read_rows(text))
    qs=[(int(d=='от берега'),int(g)-1) for d,g in re.findall(r'· (к берегу|от берега) / ([12])',h[-1]['screen'])]
    need(len(qs)==12,'requests')
    return dict(possible=sorted(observer.possible),cost=len(observer.sources),actions=observer.sources,
                answers=[observer.predict(i,qs[i*4:i*4+4]) for i in range(3)])
