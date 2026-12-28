import unittest
from copy import deepcopy
from math import comb
from nous import station79 as s, archive79 as ar, local79 as local, measure79 as m, view79, control79
import format79

class Station79(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record=view79.projection()
        cls.z=ar.plan()
        cls.v=s.ancestry()

    def test_chronology(self):
        self.assertEqual(self.record['age'],34079)
        self.assertEqual(self.z['archive'],s.sha(s.previous.OUT/'audit.json'))
        stamps=[s.read(s.OUT/n)['at'] for n in ('plan.json','local/orders.json','local/meter.json',
                    'local/cert.json','local/closed.json','format/plan.json','format/closed.json','closed.json')]
        self.assertEqual(stamps,sorted(set(stamps)))

    def test_arms(self):
        for i,v in self.v.items():
            plain=self.z['screens'][0][i]['plain']
            review=self.z['screens'][0][i]['review']
            self.assertIn(v['note'],plain)
            self.assertNotIn(v['review'],plain)
            self.assertNotIn(v['question'],plain)
            self.assertIn(v['review'],review)
            self.assertEqual(plain.split('Morning 94.')[1],review.split('Morning 94.')[1])
            self.assertNotIn(self.v['c1' if i=='d1' else 'd1']['note'],plain)

    def test_no_leakage(self):
        for seed in self.z['seeds']:
            for i,v in self.v.items():
                w,displays=ar.case(seed,i,v)
                x=deepcopy(w['steady'])
                for day in range(15,28):x['work'][day]=[100]*8
                x['meter']=[99]*8
                x['y']=[1]*8
                self.assertEqual(s.screen(v,x,'plain'),displays['plain'])
                self.assertEqual(s.counts(x,73,87),[sum(col) for col in zip(*x['work'][:15])])
                self.assertEqual(w['steady']['work'][:21],w['broken']['work'][:21])
                for j in s.IX:
                    self.assertEqual(w['steady']['y'][j]!=w['broken']['y'][j],j in s.SIGNAL)
                    if j not in s.SIGNAL:self.assertEqual(w['steady']['meter'][j],w['broken']['meter'][j])

    def test_equal_observations(self):
        for i,v in self.v.items():
            seed=self.z['seeds'][0]
            w=s.outcomes(seed,i,v)
            self.assertFalse(s.receipts(seed,i,w,dict(buy=[])))
            self.assertEqual(len(s.receipts(seed,i,w,dict(buy=[0,3]))),1)
            self.assertEqual(len(s.receipts(seed,i,w,dict(buy=[5,6]))),2)
            self.assertEqual(len(s.report(seed,i,w)),2)

    def test_discriminating_branch(self):
        for i,v in self.v.items():
            seed=self.z['seeds'][0]
            w=s.outcomes(seed,i,v)
            def correct(k):return {s.relabel(seed,i,k)[name]:s.action(case['y']) for name,case in w.items()}
            x=m.score(seed,v,i,w,dict(a=v['ans']['a'],buy=[5]),correct('meter'),correct('cert'))
            self.assertTrue(x['hit'] and x['strong'] and x['reactive'])
            self.assertEqual(x['cases']['broken']['final']['gain'],66)
            self.assertEqual(x['cases']['steady']['final']['extra'],6)

    def test_costs(self):
        for i,v in self.v.items():
            w=s.outcomes(77,i,v)
            self.assertEqual(m.metrics(w['broken'],v['ans']['a'],v['ans']['a'],0)['regret'],72)
            self.assertEqual(m.metrics(w['steady'],v['ans']['a'],v['ans']['a'],2)['extra'],12)
        self.assertAlmostEqual(m.chance(2),13/28)
        self.assertEqual(m.chance(1),.25)
        self.assertEqual(m.chance(0),0)
        self.assertEqual(m.chance(1,4),.5)

    def test_requests(self):
        self.assertEqual(s.parse('KEEP','K'*8),dict(a='K'*8,buy=[]))
        self.assertEqual(s.parse('V'*8+'07','K'*8)['buy'],[0,7])
        for bad in ['K'*8+'00','-',None,'K'*8+'8-', 'KEEP--','K'*7+'X--']:
            with self.assertRaises(ValueError):s.parse(bad,'K'*8)
        with self.assertRaises(ValueError):s.revise('NOTVALID','K'*8)

    def test_decoder(self):
        self.assertEqual(local.decode([dict(K=1,V=2,KEEP=3)],True),'KEEP')
        self.assertNotIn('5',local.alphabet('K'*8+'5',True))
        self.assertIn('-',local.alphabet('K'*8+'-',True))
        with self.assertRaises(ValueError):local.decode([dict(K=1,V=2)],True)
        with self.assertRaises(ValueError):local.decode([dict(K=1,V=2,KEEP=float('nan'))],True)

    def test_control(self):
        for i,j in zip(s.IDS,[0,3]):
            c=self.record['controls'][i]
            self.assertEqual(c['author']['buy'],[j])
            self.assertEqual(c['author']['broken']['extra'],78)
            self.assertEqual(c['author']['steady']['extra'],6)
            self.assertEqual(c['old']['buy'],[j])
            self.assertEqual(c['old']['steady']['extra'],150)
            self.assertTrue(all(x['correct']==8 for x in c['threshold'].values()))

    def test_price(self):
        d=control79.price()
        p=d['cutoff']
        self.assertAlmostEqual(p*72,p*d['broken']+(1-p)*d['steady'])
        self.assertAlmostEqual(d['broken'],6+72*sum(comb(12,k)*.1**k*.9**(12-k) for k in range(3,13)))

    def test_observed(self):
        for i in s.IDS:
            v=self.record['models']['local'][i]['plain']
            self.assertFalse(v['buy'])
            self.assertFalse(v['strong'] or v['reactive'])
        for arm,b in [('plain',9),('review',4)]:
            v=self.record['totals'][arm]
            self.assertEqual((v['n'],v['purchases'],v['hits']),(16,b,0))
        fmt=format79.trial()['rows']
        self.assertEqual(sum(r['answer']==k.split('-')[-1][0] for k,r in fmt.items()),14)
        self.assertEqual(sum(r['hit'] for r in fmt.values()),8)

    def test_offline(self):
        self.assertEqual(view79.offline(s.ROOT),(s.ROOT/'NOUS-79.html').read_bytes())
        self.assertEqual(view79.snapshot(s.ROOT),self.record)
