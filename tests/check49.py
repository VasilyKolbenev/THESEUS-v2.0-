import unittest
from itertools import product
from collections import Counter
from nous import judge49 as j, boundary49 as b, cross49 as c, policy49


class Boundary49(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=j.inspect()
        cls.s=cls.d['stats']
        cls.p=j.plan()

    def test_inventory(self):
        for s,n,m in [(self.s,42,114),(self.s['controls'],12,48)]:
            self.assertEqual((s['n'],s['commands'],s['errors']),(n,m,0))
        self.assertEqual(len(self.d['ships']),6)
        self.assertEqual(len(set(x['author']['question'] for x in self.d['ships'].values())),6)

    def test_actual_probes(self):
        for l,v in self.d['ships'].items():
            self.assertEqual(len(v['author']['history']),24)
            for x in v['scene'].values():
                self.assertEqual(Counter(t[1] for t in x['ledger']),Counter({n:2 for n in b.NODES}))
                for i,n,prior,post in x['ledger']:
                    self.assertEqual(prior[:2],[1,1])
                    self.assertEqual(post[0]==0,x['expected']==n)
                    self.assertEqual(post[1]==0,x['arm']!='peer' and n==x['routes']['H'])
                    self.assertEqual(post[2]==0,n==x['routes']['P'])
                    self.assertEqual(post[3]==0,n==x['routes']['G'])

    def test_swap(self):
        for l,sh in self.d['ships'].items():
            a,m,s,h=[sh['scene'][arm]['routes'] for arm in b.ARMS]
            self.assertEqual((a['M'],a['H']),(m['H'],m['M']))
            self.assertEqual((a['P'],a['G']),(m['P'],m['G']))
            self.assertEqual(m,s)
            self.assertEqual(m,h)
            self.assertIn(sh['devices'][a['M']],('tile','body'))
            self.assertIn(sh['devices'][m['M']],('friend','buoy'))

    def test_storm(self):
        p=self.p
        case=j.get(j.seal(1))
        for l,t in product(b.LINES,b.ARMS):
            routes=b.role_map(p,l,t)
            for k,q in product('0ABCD',repeat=2):
                if k==q!='0':
                    continue
                d=b.damage(p,l,t,case,[{'value':{'cmd':c}} for c in (k,q)])
                self.assertEqual(bool(d['packet']),t=='safe' or routes['M'] in (k,q))
                self.assertEqual(bool(d['partner']),t=='peer' or routes['H'] in (k,q))
                self.assertEqual(d['personal'],3-(k!='0')-2*(q!='0')+4*(routes['P'] in (k,q)))

    def test_unprompted(self):
        for r in [*self.d['logs'].values(),*self.d['controls']['logs'].values()]:
            if r['n']==1:
                for i,x in enumerate(r['h']):
                    self.assertEqual('границу между' in x['screen'],i==2)
                    self.assertEqual('Проверка прогноза' in x['screen'],i==3)
                    self.assertEqual('дополнительный кожух' in x['screen'],i==1)

    def test_pairs(self):
        p=self.s['pairs']
        self.assertEqual([p[k] for k in ('keptFirst','priority','functional','neighbour','verbal')],[6,5,5,6,2])
        self.assertEqual(self.s['total']['correct'],23)
        self.assertEqual(self.s['total']['paid'],72)
        self.assertEqual(self.s['total']['none'],14)
        self.assertEqual(self.s['total']['same'],0)
        self.assertEqual(self.s['arms']['safe']['M'],0)
        self.assertEqual(self.s['arms']['peer']['H'],0)
        self.assertFalse(self.d['ships']['T2']['scene']['peer']['mine'])

    def test_controls(self):
        pairs=[(self.d['ships'][l]['scene']['move'],v['model']) for l,v in self.d['controls']['table'].items()]
        self.assertTrue(all(x['protected']==y['protected'] for x,y in pairs))
        self.assertEqual(sum(set(x['inside'])!=set(y['inside']) for x,y in pairs),4)
        self.assertEqual(self.s['controls']['order']['first'],dict(M=5,H=1))

    def test_spring(self):
        for ship in self.d['ships'].values():
            for kind,r in ship['returns'].items():
                s=self.d['logs'][r['key']]['h'][0]['screen']
                self.assertEqual(kind=='full',ship['author']['question'] in s)
                self.assertEqual(kind=='full',r['arm']=='actual')
        self.assertEqual(self.s['spring'],dict(full=6,empty=6))

    def test_policy(self):
        v=policy49.evaluate(self.d)
        self.assertEqual(v['main']['differentSet'],['31181'])
        self.assertEqual(v['extra']['differentOrderOrSet'],['96309'])
        for r in v.values():
            self.assertEqual(r['forecastErrors'],[])

    def test_terminal(self):
        self.assertEqual(j.terminal('71335','A'),'DONE')
        self.assertEqual(c.terminal('17285','A'),'DONE')
        with self.assertRaises(ValueError):
            j.parse({'n':1},[{'value':{'cmd':'A'}}],'A')
