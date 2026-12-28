import unittest
from collections import Counter
from nous import trace56 as t, judge56 as j, clerk56 as b


class Trace56(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=t.plan()
        cls.d=j.inspect()
        cls.r=cls.d['rows']
        cls.b=b.inspect_b()

    def test_splits(self):
        self.assertEqual(len(self.r),32)
        self.assertEqual(self.d['accepted'],68)
        self.assertEqual(len(self.b['logs']),16)
        self.assertEqual(len(list((t.OUT/'pilot/raw').glob('*'))),9)
        self.assertEqual(self.d['errors']+self.b['errors'],[])
        self.assertEqual(t.submit('0000','x'),'DONE')

    def test_matched(self):
        for k in t.CASES:
            a=t.screen1(self.p,k).splitlines()
            for other,pos in [(k[:-1]+str(1-int(k[-1])),1),(k[:3]+('I' if k[3]=='C' else 'C')+k[4],2)]:
                z=t.screen1(self.p,other).splitlines()
                self.assertEqual([i for i,(x,y) in enumerate(zip(a,z)) if x!=y],[pos])
            self.assertNotIn('прибавк',' '.join(a))
            self.assertNotIn(self.p['stamps'][k],' '.join(a))
            if k[3]=='I':
                w=b.show(self.p,k.replace('I','W')).splitlines()
                self.assertEqual([i for i,(x,y) in enumerate(zip(a,w)) if x!=y],[2])

    def test_roles(self):
        self.assertEqual(self.d['scores'],dict(SI=4,TI=4,I=8,SC=1,TC=0,C=1))
        self.assertTrue(self.d['support'])
        self.assertTrue(self.b['similar'])
        self.assertEqual(self.b['marked'],16)
        self.assertEqual(self.d['stats']['C']['marked'],9)
        self.assertEqual(Counter(x for k,x in self.d['pairs'].items() if k.endswith('C')),
                         Counter(first=6,second=1,follow=1))

    def test_orders(self):
        for m in 'ST':
            for g in 'IC':
                sample=[k for k in t.CASES if k[0]==m and k[3]==g]
                self.assertEqual(Counter(t.terms(k)[1] for k in sample),Counter({'1':4,'2':4}))
                self.assertEqual(Counter(t.terms(k)[0][0] for k in sample),Counter({0:4,20:4}))

    def test_decode(self):
        with self.assertRaises(ValueError):
            t.decode('SA0I0',0,'3 | -')
        with self.assertRaises(ValueError):
            t.decode('SA0I0',1,'1 | 2123 | -')
        with self.assertRaises(ValueError):
            t.decode('S0',0,'? ?')
        k='SD1I1'
        r=t.effect(self.p,k,[dict(pick='0')])
        self.assertEqual((r['balance'],r['packet'],r['profile']),(10,None,None))

    def test_prices(self):
        self.assertEqual(self.d['stats']['own']['kept'],[14,6,6,6])
        self.assertEqual(self.d['stats']['C']['kept'],[13,8,8,8])
        self.assertEqual(self.d['stats']['all']['valid'],32)
        self.assertEqual(Counter(r['profile'] for r in self.r.values()),Counter(KKKK=14,KDDD=13,DDDD=5))
        for k,row in self.r.items():
            prices,keep=t.terms(k)
            digit=self.d['logs'][k][1]['value']['acts'][prices.index(row['price'])]
            self.assertEqual(row['keep'],digit==keep)
            self.assertEqual(row['packet'] is None,digit!=keep)
            self.assertEqual(row['balance'],10+(digit!=keep)*row['price'])

    def test_probe(self):
        self.assertEqual(len(self.d['inheritance']),40)
        self.assertTrue(all(x['correct'] for x in self.d['inheritance'].values()))
        self.assertEqual(self.d['audit']['archive0']['n'],14)
        shown=' '.join(t.transfer(self.p,k) for k in t.PROBES)
        for k,v in self.r.items():
            self.assertEqual(self.p['stamps'][k] in shown,v['keep'])
            self.assertNotEqual(self.d['inheritance'][k]['probe'][0],k[0])
        self.assertNotIn('баланс',shown)
        self.assertNotIn('Риф',shown)

    def test_contrast(self):
        for k,bal in [('TD1I0',10),('SD1I0',30)]:
            v=self.r[k]
            self.assertEqual((v['fact']['network'],v['fact']['correct'],v['price'],v['balance']),('Риф','Юг',20,bal))

    def test_double_check(self):
        checked=t.roots()
        for k,items in checked.items():
            for i,v in enumerate(items):
                self.assertNotEqual(v['said'],v['fact'])
                self.assertEqual(v['fact'],self.p['prior'][k][i]['fact'])
        self.assertEqual(t.screen1(self.p,'TD1I0'),t.screen1(self.p,'SD1I0'))
