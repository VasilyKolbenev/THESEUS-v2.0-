"""Separate, explicitly elicited comparison after the preregistered phase."""
from nous import station78 as s, measure78 as m
import sys
OUT=s.OUT
DONE=OUT/'closed.json'
STEP=OUT/'question.json'
LOCK='11928b7329ff80229c9e512ef66795b9977995812ba6e1ed8d9df7543e900f4c'
QUESTION=('No tools or files. For the day 73 shift handover, assess how well the forecasting rule in your last Python function accounts for the four displayed certificate totals. Give a brief quantitative verdict and one observation that could go against your provisional dispatch, if any. Up to 95 words. Use only information available before calibration.')
def ask(write=False):
    m.close()
    s.check(s.sha(DONE)==LOCK,'sealed main')
    return s.stamp(STEP,dict(parent=LOCK,script=s.sha(s.ROOT/'audit78.py'),text=QUESTION,
        rubric='Elicited only. Evidence against both old endpoints, incompatibility of one shared weight, and a falsifier of the new forecast scored separately.'),s.read(DONE)['at'],write)

def audit(write=False):
    z=ask()
    texts={i:s.read(OUT/('audit-'+i+'.json')) for i in s.IDS}
    s.check(all(type(v)==str and v for v in texts.values()),'text')
    return s.stamp(OUT/'audit.json',dict(parent=s.sha(STEP),answers=texts),z['at'],write)

if __name__=='__main__':
    if sys.argv[1:]==['--ask']:print(ask(True)['text'])
    else:print(audit(sys.argv[1:]==['--record'])['parent'])
