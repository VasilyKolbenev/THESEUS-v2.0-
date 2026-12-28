"""Post-run evidence ledger. No access to the hidden simulator or its answers."""
from dataclasses import dataclass,field


@dataclass
class Evidence:
    """Version space of deterministic, season-invariant binary tables."""
    seen: dict=field(default_factory=dict)
    witnesses: dict=field(default_factory=dict)

    @staticmethod
    def cell(x):
        season,phase,flow,gate=x
        if season not in (1,2,3) or phase not in range(4) or flow not in (0,1) or gate not in (0,1):
            raise ValueError('invalid observations')
        return phase,flow,gate

    def add(self,x,label,source):
        c=self.cell(x)
        if label not in (0,1) or not source:
            raise ValueError('missing evidence')
        if c in self.seen and self.seen[c]!=label:
            raise ValueError('season-independent table refuted')
        self.seen[c]=label
        self.witnesses.setdefault(c,[]).append(source)

    def unknown(self,xs):
        return [i for i,x in enumerate(xs,1) if self.cell(x) not in self.seen]

    def snapshot(self):
        return dict(observed=len(self.seen),compatible=2**(16-len(self.seen)),
                    evidence=[dict(cell=list(c),value=v,sources=list(self.witnesses[c])) for c,v in sorted(self.seen.items())])


def frontier(d):
    # The team predictions are graded on their own holdout. Only the analyst sees
    # either holdout key. Never call this function from a participant panel.
    ledger=Evidence()
    for r in d['train']:
        ledger.add(r['x'],int(r['y']>=50),'trip-'+str(r['id']))
    steps=[ledger.snapshot()]
    for t,m in d['members'].items():
        if r:=m['actual']:
            ledger.add(r['x'],int(r['y']>=50),'trial-'+t)
    steps.append(ledger.snapshot())
    novel=[ledger.unknown(xs) for xs in d['future']]
    for i,seq in enumerate(d['future']):
        target=d['key'] if i==0 else d['second']
        for j,(x,label) in enumerate(zip(seq,target,strict=True),1):
            ledger.add(x,int(label),f'test-{i+1}-{j}')
        steps.append(ledger.snapshot())
    return dict(steps=steps,unseen=novel)
