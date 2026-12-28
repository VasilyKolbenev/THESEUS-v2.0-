"""A research-side provenance check, never injected into the frozen sessions."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Report:
    label:str
    subject:str
    value:str
    source:str
    event:str=''
    parents:tuple=()
    qualification:str=''

class Provenance:
    """Count observation events for a specific claim, not references to it.

    A caller authenticates observations before intake. An event id is not a
    proof of independence. Reports never promote themselves to measurements.
    """
    def __init__(self):
        self.items={}
        self.events={}
    def add(self,r):
        if not all((r.label,r.subject,r.value,r.source)) or r.label in self.items:
            raise ValueError('Missing field or duplicate id')
        if r.source not in ('report','observation'):raise ValueError('Source')
        if (r.source=='observation') != bool(r.event):raise ValueError('Event type')
        if r.source=='observation':
            if r.parents:raise ValueError('An observation cannot be a copy')
            if r.event in self.events and self.events[r.event]!=(r.subject,r.value):
                raise ValueError('Observation already bound to another claim')
            self.events[r.event]=(r.subject,r.value)
        for label in r.parents:
            p=self.items.get(label)
            if p is None or (p.subject,p.value)!=(r.subject,r.value):
                raise ValueError('Unknown parent or claim mismatch')
        self.items[r.label]=r
    def audit(self,subject,value):
        seen=[r for r in self.items.values() if r.subject==subject and r.value==value]
        obs=sorted(k for k,v in self.events.items() if v==(subject,value))
        conflicts=sorted({v for s,v in self.events.values() if s==subject and v!=value})
        return dict(subject=subject,value=value,reports=[r.label for r in seen if r.source=='report'],
                    observations=obs,conflicts=conflicts,qualifications=[r.qualification for r in seen if r.qualification],
                    status='conflict' if conflicts else 'observed' if obs else 'unverified')
def moscow():
    from .will33 import origin,act,roster
    import re
    v=origin('1')['future32']['news']
    data=[('32.10',v[2]['text'],'',()),('32.15',v[3]['text'],'Запрошена сверка',('32.10',)),
          ('33.05',act(roster(),'1').text,'Проверить у инженеров',('32.15',))]
    db=Provenance()
    for label,text,qual,parents in data:
        if not re.search(r'Лип[аы].{0,85}A(?:/|, клапан )13',text):raise ValueError('Recheck annotation')
        db.add(Report(label,'Липа','A13','report',parents=parents,qualification=qual))
    return db.audit('Липа','A13')
if __name__=='__main__':
    from .will33 import OUT,read,save,check,sys
    p=OUT/'provenance.json'
    if not p.exists():save(p,moscow())
    check(read(p)==moscow(),'Provenance')
    sys.stdout.reconfigure(encoding='utf-8')
    print(moscow())
