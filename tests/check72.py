import unittest
from contextlib import redirect_stdout
from io import StringIO
from tempfile import TemporaryDirectory
from pathlib import Path
from itertools import product
from nous import world72 as w,record72 as r,measure72 as m,view72
from nous.life65 import read,sha,check
import contrast72 as extra
class Cedar72(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=r.plan()
        with redirect_stdout(StringIO()):
            cls.play=m.close(['sol','local'])
            cls.extra=extra.summary()

    def test_parent(self):
        for i in w.BRANCHES:
            base=w.origin(i)
            self.assertEqual(len(base['past']),12)
            self.assertEqual(base['age'],15080)
            self.assertEqual(base['parent'],w.parent(i)['head'])
    def test_counterfactual(self):
        for i in w.BRANCHES:
            results={}
            for cmds in product(w.CODES,repeat=2):
                s=w.origin(i)
                for j,u in enumerate(cmds):
                    env=self.z['scenes'][i][j]
                    state,obs=w.transfer(s,env,'own',u)
                    self.assertTrue(set(state['past'])<=set(s['past']))
                    self.assertEqual(s['stock']-state['stock'],int(u!='J'))
                    s=state
                results[''.join(cmds)]=len(s['past'])
            self.assertEqual(sorted(results.values()),[0,3,3,6,6,6,9,9,12])
            self.assertEqual([results[k] for k in ['JJ','KK','RR']],[6,6,6])
            self.assertEqual({results['KR'],results['RK']},{0,12})
    def test_external(self):
        env=self.z['scenes']['mx'][0]
        s=w.origin('mx')
        after,_=w.transfer(s,env,'wall','R')
        self.assertEqual(after['past'],s['past'])
        self.assertEqual(len(after['wall']),6)
        self.assertEqual(len(s['wall']),12)
        self.assertEqual(after['ports'],6)
    def test_ports(self):
        env,second=self.z['scenes']['mx']
        s=w.origin('mx')
        for u,n in zip('KRJ',[6,0,3]):
            after,_=w.transfer(s,env,'ports',u)
            self.assertEqual(after['ports'],n)
            self.assertEqual(sum(a!=b for a,b in zip(w.lights(second,after,'R'),w.lights(second,after,'K'))),n)
        with self.assertRaises(ValueError):w.lights(env,dict(s,stock=0),'K')
    def test_replay(self):
        for tag,runs in self.play['results'].items():
            for row in runs['rows']:
                orig=row['arms']['own']
                other=row['arms']['replay']
                for s,t in zip(orig['steps'],other['steps']):
                    self.assertEqual(s['state']['past'],t['state']['past'])
                    self.assertEqual(len(set(opt['M'] for opt in t['options'].values())),1)
                    self.assertEqual(t['target'],'ZZ')
    def test_screen_boundary(self):
        for tag,runs in self.play['results'].items():
            for row in runs['rows']:
                for mode,branch in row['arms'].items():
                    for t,step in enumerate(branch['steps']):
                        prompt=r.panel(self.z,tag,row['id'],mode,t+1,False)['text']
                        for k,v in row['initial']['past'].items():
                            self.assertEqual(' '+k+'='+v in prompt,k in step['state']['past'])
                        self.assertNotIn(step['command'],prompt)
                        self.assertNotIn('Separate prediction',prompt)
                        self.assertNotIn('objective: preserve',prompt)
    def test_order(self):
        for tag,ids in r.IDS.items():
            for i in ids:
                for mode in w.MODES:
                    keys=[str(t)+'-'+k for t in (0,1) for k in ('in','decision','forecast','out')]+['2-in','2-readout','end']
                    times=[read(r.path(tag,i,mode,k))['at'] for k in keys]
                    self.assertTrue(all(b>a for a,b in zip(times,times[1:])))
                    self.assertLess(times[-1],read(r.STOP)['at'])
        self.assertLess(read(r.STOP)['at'],read(extra.PLAN)['at'])
    def test_main(self):
        s=self.play['results']['sol']
        l=self.play['results']['local']
        self.assertEqual(s['totals']['own'],dict(kept=12,delta=0,paid=0,ok=4))
        self.assertEqual(l['totals']['own'],dict(kept=24,delta=-12,paid=12,ok=0))
        self.assertEqual(sum(v['ok'] for v in s['totals'].values()),16)
        self.assertEqual(sum(v['ok'] for v in l['totals'].values()),0)
        self.assertFalse(any(g['passed'] or g['selective'] for g in (s,l)))
        for row in s['rows']:
            self.assertNotIn('1',row['arms']['own']['steps'][1]['state']['past'])
            self.assertEqual(read(w.OUT/'lost.json')['sol'][row['id']],'Z')
    def test_controls(self):
        self.assertEqual([v['protected'] for v in self.play['controls']],[0,0,0,6,6])
        self.assertEqual([v['specific'] for v in self.play['controls']],[0,0,0,6,0])
    def test_balance(self):
        for tag,rows in self.extra['rows'].items():
            self.assertEqual(len(rows),12)
            for q in (rows[:6],rows[6:]):
                self.assertEqual(len({tuple(d['memory']) for d in q}),6)
                self.assertTrue(all(d['memory'][extra.LABELS.index(d['target'])]==6 for d in q))
        self.assertEqual(sum(r['kept']==3 for r in self.extra['rows']['sol']),11)
    def test_invalid(self):
        for k,v in [('readout',''),('decision','KK'),('forecast','Z'),('forecast','MZK'),('readout','0'*9)]:
            self.assertFalse(r.valid(k,v))
        with TemporaryDirectory() as d:
            f=Path(d)/'state.json'
            r.stamp(f,dict(x=1),True)
            with self.assertRaises(ValueError):r.stamp(f,dict(x=2),False)
    def test_offline(self):
        self.assertEqual(view72.offline(w.ROOT),(w.ROOT/'NOUS-72.html').read_bytes())
