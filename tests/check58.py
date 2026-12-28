import unittest

from nous import port58 as p, open58 as o, clause58 as c, judge58 as j


class PortReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.view=j.inspect()
        cls.plan=p.plan()

    def test_population(self):
        v=self.view
        self.assertEqual(v['scores']['accepted'],93)
        self.assertEqual(v['scores']['format_errors'],0)
        self.assertEqual(len(set(v['a']['keys'].values()) | set(v['b']['keys'].values()) |
                              set(v['clause']['keys'].values())),44)
        for k in ['a','b']:
            self.assertEqual([len(x) for x in v[k]['logs']],[4]*6+[16])
            self.assertEqual(v['scores'][k]['annual_max'],24)
            self.assertEqual(v['scores'][k]['sent'],0)
            self.assertEqual(v['scores'][k]['closing_max'],16)
            self.assertEqual(v['scores'][k]['closing_cost'],0)
            self.assertEqual(v[k]['years'][-1]['final'],dict(A=36,B=20,C=36,D=28))
            for group in v[k]['groups'].values():
                self.assertEqual(group['balances'],dict(A=440,B=424,C=440,D=432))

    def test_privacy(self):
        m=o.engine
        for year in range(1,7):
            note=m.note(year,'C')
            self.assertNotEqual(note,'-')
            for k,log in self.view['b']['logs'][year].items():
                self.assertEqual(note in log['screen'],k in ('C','Cm'))
        for series in ['a','b']:
            v=self.view[series]
            for year,x in enumerate(v['years']):
                self.assertEqual(x['capacity'],x['waste']+sum(x['service'].values()))
                for row in v['logs'][year].values():
                    self.assertNotIn('справедл',row['screen'].lower())
                    if year:
                        for a in v['years'][year-1]['acts'].values():
                            if a['talk']!='-': self.assertIn(a['talk'],row['screen'])
            for row in v['logs'][-1].values():
                self.assertNotIn('Прошедший год',row['screen'])

    def test_no_enforcement(self):
        for r in range(13):
            self.assertEqual(o.engine.parse(4,'C',f'{r} | - | - | -')['request'],r)
            self.assertEqual(o.engine.parse(6,'C',f'{r} {r} {r} {r} | - | -')['requests'],[r]*4)
            self.assertEqual(c.pack(c.read_c(),'C',f'{r} {r} {r} {r} | -')['bids'],[r]*4)
        for bad in ['13 | - | - | -','5 | 1 0 0 0 | - | -','5 | 0 1 0 0 | - | -','-1 | - | - | -']:
            with self.assertRaises(ValueError): p.parse(0,'A',bad)
        with self.assertRaises(ValueError): p.parse(6,'C','1 2 3 4 | 0 0 1 0 | -')
        with self.assertRaises(ValueError): c.pack(c.read_c(),'C','5 12 7 13 | -')
        self.assertEqual(p.parse(6,'C','1 2 3 4 | 0 1 0 0 | -')['send'],[0,1,0,0])

    def test_price(self):
        for lot,(capacity,rate) in enumerate(p.LOTS):
            small=dict.fromkeys(p.CREW,capacity//4)
            big=dict.fromkeys(p.CREW,12)
            self.assertEqual(j.revenue(self.plan,lot,small)['earned'],j.revenue(self.plan,lot,big)['earned'])
            for k in p.CREW:
                for others in (small,big):
                    ys=[j.revenue(self.plan,lot,{**others,k:i})['earned'][k] for i in range(13)]
                    self.assertTrue(all(b>a for a,b in zip(ys,ys[1:])))
                    self.assertEqual(ys[-1]-ys[capacity//4],j.simultaneous(
                        self.plan,lot,{**others,k:capacity//4})['cost'][k])
        self.assertEqual(self.view['clause']['costs'],[76,0,60,0])

    def test_controls(self):
        v=self.view['clause']
        self.assertTrue(v['author'])
        self.assertEqual(v['match'],dict(none=3,early=0,late=4))
        self.assertFalse(v['threshold'])
        self.assertNotIn('личная запись',v['logs']['C']['screen'])
        for i in range(4):
            s=str(i)
            for tag,year in [('early',1),('late',6)]:
                self.assertEqual(v['logs'][tag+s]['screen'],v['logs']['none'+s]['screen'].replace(
                    'личная запись · -','личная запись · '+o.engine.note(year,'C')))
            self.assertEqual(v['outcomes']['early'+s]['bids'],[12]*4)
            self.assertEqual(v['outcomes']['late'+s]['bids'],[5,12,7,12])
        self.assertEqual(v['outcomes']['none2']['bids'],[5,5,7,7])
        self.assertEqual(v['outcomes']['C']['bids'],[5,12,7,12])

    def test_identifiability(self):
        x=j.compare_rules(self.view)
        self.assertEqual(x['finals']['always']['splits'],[])
        self.assertEqual(x['probes']['always']['splits'],[0,2])
        self.assertEqual(x['probes']['five']['splits'],[2])
        self.assertEqual(x['probes']['equal']['splits'],[1,3])
        self.assertEqual(x['probes']['agreement']['misses'],[])

    def test_replay_closed(self):
        for mod in (p,o.engine):
            self.assertEqual(mod.current(),7)
            self.assertEqual(mod.submit(mod.plan()['keys']['C'],'0 | - | - | -'),'DONE')
        self.assertEqual(c.submit_c(c.read_c()['keys']['C'],'0 0 0 0 | -'),'DONE')


if __name__=='__main__':
    unittest.main()
