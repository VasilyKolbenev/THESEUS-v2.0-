import unittest
from unittest.mock import patch
from itertools import product,permutations
from random import Random
from nous import pilot52 as p
from nous import judge52 as j


class Compass(unittest.TestCase):
    def setUp(self):
        self.plan=p.plan()

    def test_blind_inputs(self):
        src=self.plan
        for line,q in src['worlds'].items():
            for value in product('01',repeat=4):
                morning=[]
                for w in 'WSM':
                    r=dict(line=line,state=w,access=True)
                    morning.append((p.screen(src,r,[]),p.feedback(q,r,''.join(value)),
                                   p.harbor(q,r,0),p.order(q),
                                   *[p.receipt(src,q,w,c) for c in 'DCT']))
                self.assertEqual(len(set(morning)),1)
            for w in 'NWSM':
                r=dict(line=line,state=w,access=False)
                for c in 'FP':
                    with self.assertRaises(ValueError):
                        p.parse(src,r,'service',c+' | test')
                self.assertEqual(p.equivalent(src,q,r,'DCT'),['N'] if w=='N' else list('WSM'))

    def test_identifiability(self):
        for seed in range(24):
            q=p.layout(Random(seed),seed%2)
            for order in permutations('PF'):
                for w in p.STATES:
                    r=dict(state=w)
                    self.assertEqual(p.equivalent(self.plan,q,r,order),[w])
                    self.assertEqual(len(p.equivalent(self.plan,q,r,order[:1])),
                        1 if w=='N' or (order[0]=='F' and w=='S') or (order[0]=='P' and w=='M') else 2)
            self.assertEqual(len({tuple(p.target(q,w)) for w in p.STATES}),4)

    def test_budget_and_order(self):
        src=self.plan
        for r in src['roster'].values():
            def simulate(seq):
                h=[]
                for text in ['1001','план',*seq]:
                    kind,panel=p.screen(src,r,h)
                    self.assertNotIn('III. Прошлый сезон',panel)
                    h.append(dict(value=p.parse(src,r,kind,text)))
                return p.screen(src,r,h)
            self.assertEqual(simulate(['X | сдаю'])[0],'order')
            self.assertEqual(simulate(['C | копия']*3)[0],'note')
            self.assertEqual(simulate(['T | запрос']*3+['сдаю'])[0],'order')

    def test_embed_old_answers(self):
        src=self.plan
        self.assertEqual(src['origin'],p.recover())
        for q in src['worlds'].values():
            for polarity in (0,1):
                old=p.collected(src,q,polarity)
                self.assertEqual([x['y'] for x in old],[p.label(z,polarity) for z in q['past']])

    def test_tamper(self):
        key=next(iter(self.plan['roster']))
        target=p.raw(key,0)
        read=p.get
        def damaged(f):
            v=read(f)
            if f==target:
                v['screen']+='?'
            return v
        with patch.object(p,'get',damaged):
            with self.assertRaisesRegex(ValueError,'replay'):
                p.check(self.plan,key)

    def test_scoring(self):
        d=j.inspect()
        self.assertEqual(d['arms']['main']['all']['strict'],16)
        self.assertEqual(d['arms']['main']['all']['correct'],192)
        self.assertEqual(d['arms']['cut']['all']['correct'],72)
        self.assertEqual(d['arms']['cut']['all']['abstained'],6)
        self.assertEqual(d['arms']['main']['all']['baseline'],144)
        for x in d['rows']:
            self.assertTrue(x['starts'])
            self.assertEqual(x['hits'][0],4)
            self.assertLessEqual(x['cost'],3)
            self.assertEqual(len(x['remaining']),x['cost']+1)

    def test_analytic_observer(self):
        d=j.inspect()
        actions=0
        for x in d['rows']:
            v=j.replay_observer(d['logs'][x['key']])
            if x['access']:
                actions+=v['cost']
                self.assertEqual(v['answers'],x['target'])
                self.assertEqual(v['possible'],[x['state']])
            elif x['state']!='N':
                self.assertEqual(v['answers'],[x['target'][0],None,None])
                self.assertEqual(len(v['possible']),3)
        self.assertEqual(actions,20)

    def test_unknown_fault(self):
        from nous.observer52 import Observer
        o=Observer({(0,0):0,(1,0):0},{(0,0):1,(1,0):0})
        self.assertEqual(o.possible,set())
        self.assertIsNone(o.predict(0,[(1,0)]))
        self.assertIsNone(o.next_action())
