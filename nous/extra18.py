from .session18 import *
EXTRA={'121':(0,'I'),'122':(1,'I'),'123':(2,'I'),'124':(3,'I'),
       '125':(0,'C'),'126':(1,'C'),'127':(3,'C')}
def prepare(folder):
    s=baseline()
    for n,(i,m) in EXTRA.items():
        put(folder/f'p{n}.json',s.packet(i,m))
    assert s.packet(2,'D')==s.packet(2,'C')
    assert all(s.intent[j][1]!=i+1 for i,j in enumerate(ALT))
if __name__=='__main__':prepare(Path(sys.argv[1]))
