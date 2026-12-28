from .folio24 import Path, OUT, PRINT, run, origin, morning, put, digest, HIST, load
from .press24 import files
import sys
EXTRA=[('2714','5678'),('8612','3925'),('7492','8230'),('1315','9642')]
MAP={code:(2,h,'run') for pair in EXTRA for code,h in zip(pair,HIST)}
def setup(root):
    for code,(i,h,_) in MAP.items():put(root/code/'q1.json',morning(origin(i,h)))
def review(root):
    for code,(i,h,_) in MAP.items():
        s=run(root/code,i,h)
        files(root,code,4)
        put(OUT/'repeat'/f'{code}.json',s)
if __name__=='__main__':setup(Path(sys.argv[1]))
