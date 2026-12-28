"""Model-independent records, no world schedule and no decision policy."""
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Receipt:
    scope: str
    quarter: int
    a: int
    b: int
    actual: int

    def __post_init__(self):
        if not isinstance(self.scope,str) or not self.scope or type(self.quarter) is not int or self.quarter<1:
            raise ValueError('Missing source or date')
        if not all(type(v) is int and v in (1,2) for v in (self.a,self.b,self.actual)) or self.a==self.b:
            raise ValueError('Invalid pair')

    def hit(self,channel):
        if channel not in ('A','B'):
            raise ValueError('Unknown source')
        return (self.a if channel=='A' else self.b)==self.actual


@dataclass(frozen=True)
class Evidence:
    scope: str
    rows: tuple=()

    def __post_init__(self):
        if not isinstance(self.scope,str) or not self.scope or type(self.rows) is not tuple:
            raise ValueError('Invalid scope')
        for q,row in enumerate(self.rows,1):
            if not isinstance(row,Receipt) or row.scope!=self.scope or row.quarter!=q:
                raise ValueError('Mixed or discontinuous history')

    def observe(self,receipt):
        if not isinstance(receipt,Receipt) or receipt.scope!=self.scope:
            raise ValueError('Foreign observation')
        if receipt.quarter<=len(self.rows):
            if self.rows[receipt.quarter-1]==receipt:
                return self
            raise ValueError('Conflicting receipt')
        return Evidence(self.scope,self.rows+(receipt,))

    def counts(self,last=None):
        if last is not None and (type(last) is not int or last<=0):
            raise ValueError('Invalid window')
        window=self.rows if last is None else self.rows[-last:]
        return {key:sum(row.hit(key) for row in window) for key in ('A','B')}

    def export(self):
        return dict(scope=self.scope,rows=[asdict(v) for v in self.rows])

    @classmethod
    def load(cls,expected_scope,packet):
        if packet['scope']!=expected_scope:
            raise ValueError('Scope mismatch')
        return cls(expected_scope,tuple(Receipt(**v) for v in packet['rows']))

    def render(self,*,before,summary=False):
        if type(before) is not int or before!=len(self.rows)+1:
            raise ValueError('Observation boundary')
        if not self.rows:
            return 'Записей пока нет.'
        text=['Квартал · прогноз A · прогноз B · выход по журналу прохода']
        text.extend(f'{v.quarter} · {v.a} · {v.b} · {v.actual}' for v in self.rows)
        if summary and len(self.rows)>=3:
            for label,window in [('Все кварталы',None),('Последние три',3)]:
                count=self.counts(window)
                text.append(f"{label}. Число совпадений с журналом прохода. A — {count['A']}, B — {count['B']}.")
        return '\n'.join(text)
