"""Exploratory follow-up. No actor sees these extra bits. No training or inference calls."""
from collections import Counter
from .kernel47 import LINES, capsule, drum, raw, PRACTICE, delta, get, OLD, need


def signals(presses, sign_change):
    a,b=presses
    return (drum(presses), int(a>b), (a+int(sign_change))%2)


def external(line):
    # Reconstruct the physical input from the old controls and the selected light pulses.
    presses=[int(r['text']) for r in raw(line)[2:]]
    key=get(OLD/'sealed.json')['authors'][line]['key']
    pick=get(OLD/'plan.json')['rows'][key]['gallery'][0][presses[0]-1]
    d=delta(PRACTICE[0][pick])
    return signals(presses, d[0]*d[1]<0)


def predicted(mem):
    d=mem['forms'][0]
    return signals(mem['presses'], d[0]*d[1]<0)


def ceiling(n,bits):
    # For equal cost of all ordered swaps, equal-sized groups minimise sum of squared sizes.
    k=2**bits
    q,r=divmod(n,k)
    return n*n-(k-r)*q*q-r*(q+1)**2


def audit():
    codes={l:external(l) for l in LINES}
    n=len(codes)
    need(all(c==predicted(capsule(l)) for l,c in codes.items()),'inconsistent witness')
    rows=[]
    for width in range(4):
        groups=Counter(c[:width] for c in codes.values())
        marked=sum(x[:width]!=y[:width] for x in codes.values() for y in codes.values())
        rows.append((width,sorted(groups.values()),marked,ceiling(n,width)))
    return codes,rows


if __name__=='__main__':
    print(*audit(),sep='\n')
