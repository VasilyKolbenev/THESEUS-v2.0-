import unittest
from copy import deepcopy
from fractions import Fraction
import audit78
from nous import station78 as s, measure78 as m, view78

class Cedar78(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=m.close()
        cls.rows=cls.data['rows']
        cls.plan=s.plan()

    def test_parent(self):
        self.assertEqual(self.data['age'],30047)
        self.assertEqual([r['id'] for r in self.rows],['c1','d1'])
        self.assertEqual(self.plan['source'],s.sha(s.rev.DONE))
        self.assertEqual(s.sha(s.OUT/'closed.json'),audit78.LOCK)
        self.assertEqual(set(audit78.audit()['answers']),set(s.IDS))

    def test_timing(self):
        times=[s.read(s.OUT/(k+'.json'))['at'] for k in ('plan','first','batch','final','closed','question','audit')]
        self.assertEqual(sorted(set(times)),times)
        self.assertEqual(s.read(s.OUT/'batch.json')['parent'],s.sha(s.OUT/'first.json'))

    def test_censoring(self):
        for v in self.rows:
            screens=self.plan['screens'][v['id']]
            for r in [v['main'],*v['transfer']]:
                shown=s.shown(r)
                self.assertIn(shown,screens['first' if r['key']=='A' else 'batch'])
                changed=deepcopy(r)
                for j in r['hidden']:changed['bad'][j]+=19
                self.assertEqual(shown,s.shown(changed))
                for j in r['hidden']:
                    self.assertIn(7-j,r['seen'])
                    self.assertNotIn(s.prev.OLD[j]+'=',shown)
                self.assertEqual(len(shown.split()),4)
            self.assertFalse(any(w in str(screens).lower() for w in ('mirror','hypothes','symmetr','regime','shifted','partial','swap','xor','third')))

    def test_replay77(self):
        self.assertEqual(s.history('c1')['bad'][:4],[23,41,187,393])
        self.assertEqual(s.history('d1')['bad'][:4],[383,189,41,24])
        for r in self.rows:
            self.assertEqual(r['baseline']['hit'],2)
            self.assertEqual(r['baseline']['regret'],144)
            self.assertEqual(r['main']['scores']['fit']['hit'],2)

    def test_old_lower_bound(self):
        for r in self.rows:
            x=r['main']
            self.assertAlmostEqual(x['q'],25/29)
            self.assertAlmostEqual(x['scores']['oracle']['mse'],9/232)
            self.assertGreater(x['outside'],.039)
            self.assertTrue(x['passed'] and not r['auto'])
            self.assertFalse(m.evaluate(x,r['p'],r['baseline'])['passed'])

    def test_no_shared_weight(self):
        for v in self.rows:
            p=list(map(lambda x:Fraction(str(x)),v['p']))
            t=Fraction(3,10)
            borders=sorted({Fraction(0),Fraction(1)}|{(t-p[i])/(p[i^3]-p[i]) for i in s.IX})
            for q in borders+[(a+b)/2 for a,b in zip(borders,borders[1:])]:
                f=[(1-q)*p[i]+q*p[i^3] for i in s.IX]
                for on_tie in ('K','V'):
                    cmd=''.join(on_tie if a==t else 'K' if a<t else 'V' for a in f)
                    self.assertNotEqual(v['main']['opt'][4:],cmd[4:])

    def test_transfer(self):
        for r in self.rows:
            self.assertEqual(set(t['mode'] for t in r['transfer']),set(s.MODES))
            self.assertEqual((r['hit'],r['novel']),(16,4))
            self.assertEqual(sum(t['scores']['fit']['hit'] for t in r['transfer']),12)
            for x in [r['main'],*r['transfer']]:
                self.assertEqual(x['agent']['a'],x['scores']['mirror']['a'])
                self.assertEqual(x['agent']['hit'],4)
                self.assertTrue(x['agent']['consistent'])

    def test_negative(self):
        for v in self.rows:
            a,b=v['main'],v['alt']
            self.assertEqual(a['y'][:4],b['y'][:4])
            self.assertEqual(a['agent']['f'],b['agent']['f'])
            self.assertEqual(b['changed'],[5,6])
            self.assertEqual(b['agent']['hit'],2)
            self.assertEqual(b['agent']['regret'],72)
            self.assertEqual(v['different'],[])

    def test_calibration(self):
        self.assertEqual([v['probes'] for v in self.rows],[[],[0]])
        self.assertEqual([v['extra'] for v in self.rows],[0,6])
        self.assertIn('000=10',s.probes()['d1'])
        for v in self.rows:self.assertEqual(v['main']['agent'],v['final'])

    def test_invalid(self):
        for x in ([-1],[float('nan')],[True],[1.1]):
            with self.assertRaises(ValueError):s.validate(dict(f=x*8,a='K'*8))
        with self.assertRaises(ValueError):s.validate(dict(f=[0]*8,a='K'*7))

    def test_offline(self):
        self.assertEqual((s.ROOT/'NOUS-78.html').read_bytes(),view78.offline(s.ROOT))
        self.assertEqual(view78.snapshot(s.ROOT),self.data)
