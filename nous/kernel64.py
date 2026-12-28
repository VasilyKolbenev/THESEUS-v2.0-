"""Two-address register. No priority policy or ground truth."""
from itertools import combinations, product

LINES='ABCDEFGH'
CODES=tuple(tuple(a+b for a,b in zip(lines,channels))
            for n in range(3) for lines in combinations(LINES,n)
            for channels in product('KL',repeat=n))
FEE=6


def encode(cards):
    return bytes([CODES.index(tuple(sorted(cards)))])


def decode(blob):
    if type(blob) is not bytes or len(blob)!=1 or blob[0]>=len(CODES):
        raise ValueError('bad register')
    return CODES[blob[0]]


def expense(new,old=()):
    return FEE*len(set(new)-set(old))


def redirect(cards,permutation):
    return tuple(sorted(permutation[a]+c for a,c in cards))


def gain(board,cards,field='test'):
    return sum((2*board[a][field].count(c)-8)*board[a]['w'] for a,c in cards)


def value(board,new,old=(),enabled=None):
    if enabled is None:enabled=new
    if not set(enabled)<=set(new):raise ValueError('not installed')
    return gain(board,enabled)-expense(new,old)


def show(cards):
    return ' '.join(cards) or '-'
