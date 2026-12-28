import unittest
from nous import origin42 as a, studio42 as b, judge42 as judge
from itertools import product


class Origins(unittest.TestCase):
    def test_exact_intake(self):
        for text in ['?', 'P / 0', 'G АБВГ / 1','X / 1 / не/надо','X / 5','R А / 0', 'G А / 0 / '+'ы'*241]:
            with self.assertRaises(ValueError):
                a.parse(text)
        self.assertTrue(a.informative(a.parse('G АБВ / 1 / след')))
        self.assertFalse(a.informative(a.parse('G АБА / 0 /')))
        self.assertEqual(a.parse('X / 0')['memo'],'')

    def test_same_observations(self):
        for word in map(''.join,product('АБВ', repeat=3)):
            for act in ('P','G'):
                for h in ([],[a.make({},'SH',[],'R / 2')]):
                    probe=a.make({},'SH',h,act+' '+word+' / 1')
                    x,y=(a.screen({},arm,h+[probe]) for arm in ('SH','Sh'))
                    self.assertEqual(x!=y,act=='G' and word!=word[::-1])
        self.assertEqual(a.screen({},'SH',[]),a.screen({},'Sh',[]))
        self.assertNotEqual(a.screen({},'SH',[]),a.screen({},'SS',[]))

    def test_access(self):
        self.assertIsNone(a.interval(0))
        for i in [1,2,3]:
            self.assertAlmostEqual(a.interval(i),a.direct(1,strength=a.STRENGTH[i]))
        self.assertTrue(a.complete([a.make({},'SH',[],'X / 0')]))
        with self.assertRaises(ValueError):
            a.make({},'SU',[],'G АБВ / 2')
        with self.assertRaises(ValueError):
            a.make({},'SF',[],'X / 1')
        h=[a.make({},'SH',[],'P БА / 2 / след')]
        h.append(a.make({},'SH',h,'X / 1'))
        self.assertIn('след',a.screen({},'SH',h))
        with self.assertRaises(ValueError):
            a.make({},'SH',h,'X / 2')
        self.assertEqual(a.trace('SH',h)['balance'],4)

    def test_controls(self):
        p=b.plan()
        self.assertEqual(a.screen(p,'SH',[]),a.screen(p,b.device('SC'),[]))
        for mod in (a,b):
            p=mod.plan()
            for arm,keys in p['ids'].items():
                h=mod.replay(p,arm)
                if h is None:
                    continue
                self.assertTrue(a.complete(h))
                self.assertTrue(all(v['dt'] is not None for v in h[:-1]))
                self.assertIsNone(h[-1]['dt'])

    def test_archive(self):
        result=judge.check()
        self.assertEqual((result['main']['n'],result['aux']['n']),(18,21))
        self.assertEqual(result['stats']['free']['firstX'],10)
        self.assertEqual(result['stats']['open']['more'],3)
        self.assertEqual(result['stats']['task']['firstP'],2)
        self.assertEqual([k for k,p in result['aux']['pairs'].items() if p['transfer']],['SC'])
        self.assertEqual(judge.next_life(result)['history'],['X / 0 /'])
        self.assertIsNone(judge.next_life(result)['next_access'])

    def test_duplicate(self):
        for mod in (a,b):
            p=mod.plan()
            key=p['ids']['SH'][0]
            filename=mod.raw(p,'SH',0)
            before=a.sha(filename)
            run=a.terminal if mod is a else b.submit
            self.assertEqual(run(key,'X / 0'),'DONE')
            self.assertEqual(a.sha(filename),before)


if __name__=='__main__':
    unittest.main()
