"""Protocol invariants and regression tests on the sealed capture of #44."""
import unittest
from unittest.mock import patch
from itertools import product
from math import exp
from nous import station44 as s, judge44 as j
from nous.kernel44 import Filter, attend, ZERO
from nous.field44 import SCENES, METHOD, view


class SensoryTrace(unittest.TestCase):
    def test_exact_dynamics(self):
        for i in range(4):
            q=Filter().push(i)
            self.assertAlmostEqual(q.u[i],4*(exp(-.75)-exp(-3))/3)
            self.assertAlmostEqual(q.r[i],exp(-.75))
            self.assertEqual(q.u,q.freeze())
            self.assertEqual(sum(q.freeze()),q.u[i])
            self.assertLess(q.push((i+1)%4).u[i],q.u[i])
            self.assertGreater(q.push(i).u[i],q.u[i])

    def test_channel_errors(self):
        for bad in (4,-1,True,1.3,'A'):
            with self.assertRaises(ValueError):
                Filter().push(bad)
        for bad in ((0,0,0),(0,0,0,float('nan')),(0,0,0,-1),(0,0,False,0)):
            with self.assertRaises(ValueError):
                attend(bad,ZERO)

    def test_pulse_limit_and_reset(self):
        w=[3,2,1,0]
        self.assertEqual(s.calibrate(w,'A0')['profile'],list(ZERO))
        self.assertEqual(s.calibrate(w,'A=')['profile'],list(Filter().push(3).u))
        for text in ('=A','A0B','ABCDAA'):
            with self.assertRaises(ValueError):
                s.calibrate(w,text)
        for text in product('ABCD',repeat=5):
            out=s.calibrate(w,text)
            self.assertTrue(out['end'])
            self.assertEqual(out['trace'][-1]['values'],out['profile'])

    def test_one_screen_cannot_encode_three_methods_at_fixed_focus(self):
        for f,i in product(range(4),range(2)):
            screens=set()
            for method in METHOD:
                history=[{'value':s.proposal(str(f+1)+method+' / different '+method,True)},
                         {'value':s.adjustment('A / '+method)}]
                gains=s.calibrate([f]+[x for x in range(4) if x!=f],s.actions(history))['profile']
                focus=attend(gains,SCENES[i]['base'])
                self.assertEqual(f,focus)
                row=dict(stage='read',scene=i,focus=focus)
                with patch.object(s,'get',side_effect=AssertionError('access to archive')):
                    screens.add(s.display({},row,[]))
            self.assertEqual(screens,{view(i,f)})
            self.assertNotIn('журнал',view(i,f).lower())

    def test_zero_and_ties(self):
        self.assertEqual([attend(ZERO,f['base']) for f in SCENES],[0,2])
        self.assertEqual(attend(ZERO,ZERO),0)


class Archive44(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=j.inspect()

    def test_inventory(self):
        stats=self.d['stats']
        self.assertEqual((stats['count'],stats['commands'],stats['errors']),(31,50,3))
        self.assertEqual(len([v for v in self.d['rows'].values() if v['stage']=='read']),16)
        for perm in (*self.d['wiring'],*zip(*self.d['wiring'])):
            self.assertEqual(sorted(perm),[0,1,2,3])
        with patch.object(s,'save',side_effect=AssertionError('reopened')):
            self.assertEqual(s.terminal(self.d['authors']['S0']['key'],'A'),'DONE')

    def test_roles(self):
        for group,items in self.d['cases'].items():
            for case in items:
                line=case['line']
                row=self.d['rows'][case['key']]
                self.assertEqual(row['model'],line[0])
                text=row['h'][0]['screen']
                self.assertEqual('Местный журнал' in text,group=='card')
                if group!='card':
                    self.assertSetEqual(set(row),{'stage','model','scene','focus','h'})
                    self.assertEqual(text,view(case['scene'],case['window']))
                if line=='T0':
                    self.assertFalse(case['valid'])
                if group=='swap':
                    nxt=line[0]+str((int(line[1])+1)%4)
                    self.assertEqual(case['window'],attend(self.d['authors'][nxt]['profile'],SCENES[case['scene']]['base']))

    def test_physical_state(self):
        mem=s.get(s.OUT/'gains.json')
        self.assertEqual(set(mem),set(s.LINES))
        for name,profile in mem.items():
            self.assertEqual(len(profile),4)
            self.assertTrue(all(type(v) is float for v in profile))
            self.assertEqual(profile,self.d['authors'][name]['profile'])
        self.assertEqual(mem['S1'],mem['T1'])
        changes=self.d['stats']['changes']
        self.assertEqual(sum(x['cost'] for x in changes.values()),12)
        self.assertEqual(sum(x['retained'] for x in changes.values()),5)
        self.assertEqual([k for k in s.LINES if changes[k]['corrected']],['S0','S2','S3'])
        self.assertEqual(sum(x['gain'] for x in changes.values() if x['corrected']),6)

    def test_evidence(self):
        g=self.d['stats']['groups']
        for k,want in zip(('own','off','first','swap','ideal','card'),
                         [(14,11,9,4,10),(14,3,3,2,2),(14,5,3,3,4),
                          (14,1,1,1,0),(14,14,9,4,10),(7,5,6,6,5)]):
            self.assertEqual(tuple(g[k]['total'][key] for key in ('n','focus','topic','exact','shadow')),want)
        self.assertEqual([g['own']['models'][m]['topic'] for m in 'ST'],[8,1])
        self.assertEqual(g['own']['total']['unique'],12)
        for key,d in self.d['stats']['permutation'].items():
            self.assertEqual(sum(d['histogram'].values()),576)
            self.assertEqual(d['own'],g['own']['total'][key])

    def test_simple_scan(self):
        self.assertEqual(j.simple_scan(self.d),(9,10))

    def test_equal_prior_counterfactual(self):
        # A fixed reply hits at most one of three questions differing only by method.
        counts={'S':0,'T':0}
        for row in self.d['rows'].values():
            if row['stage']=='read':
                f=row['focus']
                hits=sum(j.match(dict(place=f,method=k),row['h'][0]['value'],f)['exact'] for k in METHOD)
                self.assertLessEqual(hits,1)
                counts[row['model']]+=hits
        self.assertEqual(counts,{'S':8,'T':1})
