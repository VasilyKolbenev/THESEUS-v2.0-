"""Read-only view over the main biography. No hidden observations or next-action policy."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Forecast:
    initial: str
    minimum: int
    threshold: int

    def __post_init__(self):
        if (self.initial not in ('A','B') or type(self.minimum) is not int or
            type(self.threshold) is not int or not 2<=self.minimum<=100 or
            not (self.threshold==0 or 2<=self.threshold<=self.minimum)):
            raise ValueError('Invalid original commitment')

    def check(self,value):
        if type(value) is not int or not 0<=value<=100:
            raise ValueError('Invalid count')
        return dict(miss=value<self.minimum, below=value<self.threshold if self.threshold else None)


def trace(state):
    """The fifth-year census concerns the original third-year cohort, not a second run."""
    z=state['terms35']
    a=z['first']
    f=Forecast(a['method'],a['p'],a['k'])
    rows=[]
    for i,ev in enumerate(z['events']):
        if i>=2 or ev['year']!=(3,5)[i] or ev['method'] not in z['methods']:
            raise ValueError('Invalid observation or method order')
        status=f.check(ev['observed'])
        rows.append(dict(asOf=ev['year'],cohort=3,observed=ev['observed'],**status,
                         changedFromOriginal=ev['method']!=f.initial,
                         revisedMeasurement=i>0 and ev['observed']!=rows[-1]['observed']))
    return rows
