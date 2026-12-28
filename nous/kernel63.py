"""Only numerical history and present-time readings. No evaluator or outcome input."""
from dataclasses import dataclass
from struct import pack, unpack
from .flow4 import flow


@dataclass(frozen=True)
class Helm:
    r: tuple = (0.,0.)
    u: tuple = (0.,0.)

    def act(self,pulse):
        if len(pulse)!=2 or any(type(d) is not int or abs(d)>2 for d in pulse):
            raise ValueError('bad impulse')
        return Helm(*zip(*(flow(r+d,u,6.) for r,u,d in zip(self.r,self.u,pulse))))

    def freeze(self):
        return pack('bb',*(round(32*v) for v in self.u))


def signal(blob,weather,prediction):
    gains=unpack('bb',blob)
    if weather not in (0,1) or prediction not in ('A','B'):
        raise ValueError('bad reading')
    k=gains[weather]
    return (prediction if k>0 else flip(prediction)) if k else '.'


def flip(s):
    return s.translate(str.maketrans('AB','BA'))


def arrows(blob,rows):
    return ''.join(signal(blob,w,k) for w,k in rows)


def steer(manual,allow,indicators):
    if not len(manual)==len(allow)==len(indicators)==8:
        raise ValueError('length')
    return ''.join(a if m=='1' and a!='.' else b for b,m,a in zip(manual,allow,indicators))
