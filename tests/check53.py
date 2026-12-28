import unittest
from itertools import product
from statistics import mean
from nous import judge53 as j
from nous import late53 as b
from nous import tower53 as c
from nous.lens53 import overview


class Harbor53(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=j.plan()
        cls.d=j.inspect()
        cls.late=cls.d['late']
        cls.b=list(cls.late['rows'].values())

    def test_complete(self):
        self.assertEqual(len(self.d['logs']),42)
        self.assertEqual(len(self.late['logs']),8)
        self.assertEqual(len(self.d['tower']),4)
        self.assertEqual(self.d['accepted'],130)
        self.assertEqual(sum(map(len,self.late['logs'].values())),48)
        self.assertFalse(self.d['errors'] or self.late['errors'] or list((c.BASE/'errors').glob('*')))
        self.assertLess(j.get(j.seal(1))['at'],j.get(b.ORIGIN)['at'])

    def test_two_worlds(self):
        p=self.p
        g=p['port']['big']
        self.assertEqual(g,'3')
        self.assertEqual([j.target(p,dict(world=w)) for w in j.WORLDS],[44,80])
        for route in product(j.GATES,repeat=4):
            r=''.join(route)
            a,f=[[x['seen'] for x in j.trips(p,dict(world=w,line='A'),r)] for w in j.WORLDS]
            self.assertEqual(a==f,g not in route)
            self.assertEqual([v-u for u,v in zip(a,f)],[6 if x==g else 0 for x in route])
        self.assertEqual(min(max(abs(y-44),abs(y-80)) for y in range(101)),18)

    def test_decompose(self):
        for route in product(j.GATES,repeat=4):
            for w in j.WORLDS:
                x=j.audit(self.p,dict(world=w,line='B'),''.join(route),33)
                self.assertAlmostEqual(x['mix']+x['timing']+x['adjust'],33-x['target'])
                self.assertAlmostEqual(x['upper']-x['lower'],100-x['coverage'])
                self.assertEqual(x['revenue']-x['error'],x['net'])

    def test_first(self):
        first=[x for x in self.d['rows'].values() if x['arm']=='live']
        self.assertTrue(all(x['early'] and not x['risk'] for x in first))
        x=self.d['rows'][j.find(self.p,'gap','B','live')]['end']
        self.assertEqual((x['observed'],x['mix'],x['timing'],x['forecast']),(67.5,21,2.5,44))
        self.assertEqual(self.d['arms']['gap']['live']['sample_error'],17.25)
        self.assertEqual(self.d['arms']['flat']['live']['sample_error'],2.5)

    def test_same_prefix(self):
        for w in j.WORLDS:
            for t in j.LINES:
                live,bare,trace,relay=[j.find(self.p,w,t,a) for a in j.TRACKS]
                xs=self.d['rows'][live]['visits'][:2]
                for k in (bare,trace,relay):
                    self.assertEqual(xs,self.d['rows'][k]['visits'][:2])
                    s=self.d['logs'][k][0]['screen']
                    self.assertIn(j.logbook(xs,k!=bare),s)
                    self.assertEqual('Записка диспетчера' in s,k==relay)
                    self.assertEqual(j.logbook(xs) in s,k!=bare)
        self.assertEqual([self.d['arms']['total'][a]['mae'] for a in j.TRACKS],[3.5,7.625,3.5,4])

    def test_transfer(self):
        xs=list(self.d['visits'].values())
        self.assertTrue(all(x['gates']=='24' and x['truth']==50 for x in xs))
        self.assertEqual(sorted(x['forecast'] for x in xs),[60]+[61]*7)
        for k,r in self.d['visits'].items():
            self.assertEqual('Полученная записка' in self.d['logs'][k][0]['screen'],r['arm']=='letter')

    def test_blind_second_series(self):
        for x in self.b:
            h=self.late['logs'][x['key']]
            self.assertNotIn('прибывает за смену',h[0]['screen'])
            self.assertNotIn('ведомость',h[1]['screen'])
            self.assertIn('ведомость',h[2]['screen'])
            self.assertIn('3 · 60',h[3]['screen'])
            self.assertNotIn('3',x['first']['order'])
            self.assertEqual(x['end']['order'][2],'3')
            self.assertEqual(x['net'],x['end']['net']-2)
        xs=[x for x in self.b if x['world']=='gap']
        self.assertEqual(sum(x['strict'] for x in xs),3)
        self.assertEqual(sum(x['code'][0]=='1' for x in xs),1)
        self.assertEqual([mean(x[k]['error'] for x in xs) for k in ('first','end')],[35.5,3])

    def test_observer_has_no_measurements(self):
        for w in j.WORLDS:
            self.assertNotRegex(j.dispatch(self.p,w),r'срочных \d+ из 10')
            self.assertNotRegex(c.screen(self.p,w),r'срочных \d+ из 10')
            stripped=dict(self.p,port=dict(self.p['port'],streams=None))
            self.assertEqual(j.dispatch(stripped,w),j.dispatch(self.p,w))
            a=self.d['observers'][w]['audit']
            self.assertEqual(a['missing'],[])
            self.assertEqual(a['delta_pp']['3'],-10)
            v=overview(self.p['port']['sizes'],c.schedule(self.p,w))
            self.assertEqual(v['missing'],['3'])
            self.assertEqual(v['max_mix_pp'],60)
            self.assertTrue(all('3' in r for r in v['local_gaps'].values()))
        with self.assertRaises(ValueError):
            overview({'1':2},{'A':'22'})

    def test_fixed_outputs(self):
        self.assertEqual(j.terminal(next(iter(self.d['logs'])),'1|x'),'DONE')
        self.assertEqual(b.run(self.b[0]['key'],'1|x'),'DONE')
        self.assertEqual(c.run_panel(next(iter(self.d['tower'])),'-'),'DONE')
        with self.assertRaises(ValueError):
            j.parse('first','55|x')
        with self.assertRaises(ValueError):
            b.decode('buy','2')
