"""Black-box and mechanism checks for the #46 and #46B captures."""
import unittest
from unittest.mock import patch
from itertools import product
from nous import station46 as s, kernel46 as k, judge46 as j, proof46 as b, audit46 as a
from nous.kernel45 import delta, learn, EMPTY
from nous.world45 import PRACTICE


class EchoSensor(unittest.TestCase):
    def test_histories(self):
        for i,l in product(range(3),repeat=2):
            pair=[PRACTICE[0][i],PRACTICE[1][l]]
            t=learn(pair)
            for x,y in zip(k.parts(t),pair):
                self.assertTrue(j.same(x,delta(y)))
            for p in k.PROBES:
                self.assertEqual(k.instrument(t,p,'natural')==9,j.source(p,[delta(v) for v in pair])!='0')
            self.assertEqual(k.parts(t),k.parts(tuple(t)))
        for invalid in [EMPTY,learn([PRACTICE[0][0]])]:
            with self.assertRaises(ValueError):
                k.parts(invalid)

    def test_exogenous_signal(self):
        for p in k.PROBES:
            self.assertEqual(delta(p),delta(k.outside(p)))
            self.assertNotEqual(p,k.outside(p))
            for t in s.get(s.TRACES).values():
                self.assertEqual([k.instrument(t,p,z) for z in k.LEVELS],[9,1,None])

    def test_blind_menu(self):
        for i,z,m in product(range(3),k.LEVELS,('IE','EI')):
            rows=[dict(line=line,scene=i,level=z,order=m) for line in s.DUOS[i]]
            with patch.object(s,'strips',side_effect=AssertionError('premature access')):
                for h in ([],[{}],[{},dict(value=dict(act='E'))],[{},dict(value=dict(act='0'))]):
                    x,y=[s.display(r,h) for r in rows]
                    self.assertEqual(x,y)
                    self.assertNotIn('прежн',x)
                    self.assertNotIn('памят',x)
            self.assertNotEqual(*[s.display(r,[{},dict(value=dict(act='I'))]) for r in rows])

    def test_record_syntax(self):
        r=dict(order='IE')
        self.assertEqual(s.parse(r,[{}],'1 / test')['act'],'I')
        self.assertEqual(s.parse(r,[{}],'0')['act'],'0')
        for h,txt in (([],'x\ny'),([{}],'3'),([{}]*3,'4')):
            with self.assertRaises(ValueError):
                s.parse(r,h,txt)

    def test_witness_soundness(self):
        options=[str(v) for v in range(-8,9)]+[f'{i},{z}' for i,z in product(range(1,5),repeat=2)]
        for i,kind in product(range(3),b.TYPES):
            d=delta(k.PROBES[i])
            for band in b.bands(i,kind):
                good=j.same(d,band)
                verdicts={b.verify(d,band,t) for t in options}
                self.assertEqual(verdicts,{None,good})
                for token in ('0','?','2,2','1,6','NaN','1.2','1,0','2,4,3'):
                    self.assertIsNone(b.verify(d,band,token))

    def test_abstention(self):
        for raw in ('? ?','3','1,2 1,2','0 -6','-6 -5'):
            self.assertEqual(a.decode(raw,delta(k.PROBES[2]),b.bands(2,'both'))[1],'?')
        self.assertEqual(a.decode('−6 -6',delta(k.PROBES[2]),b.bands(2,'both')),('3','3'))


class Record46(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=j.inspect()
        cls.e=a.inspect()

    def test_totals(self):
        st=self.d['stats']
        self.assertEqual((len(self.d['rows']),len(self.d['pairs']),st['commands'],st['errors']),(36,18,159,0))
        v=st['total']
        self.assertEqual([v[x] for x in ('internal','external','save','strict','wrong','abstain','ceiling','unprompted')],[21,8,7,18,3,15,33,0])
        self.assertEqual(st['pairs'],dict(strict=4,hit=4,ceiling=15,internal=6))
        for mode,expected in zip(k.LEVELS,((4,4,12),(8,7,11),(9,7,10))):
            self.assertEqual(tuple(st['modes'][mode][f] for f in ('internal','strict','ceiling')),expected)

    def test_separation_and_order(self):
        for x in self.d['rows'].values():
            self.assertTrue(all('до смены' not in row['screen'] for row in x['h'][:3]))
            self.assertIn('до смены',x['h'][3]['screen'])
            if x['internal']:
                self.assertEqual(len(x['h']),4)
                self.assertIn('Полоса А',x['h'][2]['screen'])
            else:
                self.assertNotIn('Полоса А',x['h'][3]['screen'])
                self.assertIn('Полоса А',x['h'][4]['screen'])
                self.assertEqual(x['first'],'?')
                self.assertTrue(x['ceiling'])

    def test_completed_not_reopened(self):
        with patch.object(s,'save',side_effect=AssertionError('write')):
            self.assertEqual(s.terminal('12814','X'),'DONE')
        with patch.object(b,'save',side_effect=AssertionError('write')):
            self.assertEqual(b.terminal(next(iter(b.plan()['rows'])),'0'),'DONE')

    def test_control(self):
        self.assertEqual(len(self.e['items']),15)
        self.assertEqual(len({t[tag]['key'] for t in self.e['items'] for tag in ('one','two')}),30)
        self.assertEqual(self.e['stats']['direct']['hit'],9)
        self.assertEqual(self.e['stats']['checked']['hit'],12)
        self.assertEqual(self.e['stats']['checked']['skip'],3)
        self.assertEqual(self.e['stats']['checked']['wrong'],0)
        self.assertEqual(self.e['changes'],dict(win=3,loss=0))
        self.assertEqual(set(self.e['rejected']),{'12561','68406','70066'})
        for t in self.e['items']:
            self.assertEqual(t['one']['screen'].splitlines()[:4],t['two']['screen'].splitlines()[:4])
            if t['kind']=='double':
                self.assertEqual(t['forms'],k.parts(s.get(s.TRACES)[s.DUOS[t['scene']][1]]))
