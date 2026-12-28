import unittest
from nous import judge60 as m


class VaultReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.play=m.inspect()
        cls.s=cls.play['scores']
        cls.p=m.plan()
        cls.x=cls.play['cases']

    def test_population(self):
        self.assertEqual((self.s['sessions'],self.s['accepted'],self.s['format_errors']),(36,294,0))
        self.assertEqual(len(self.play['pairs']),12)
        for group in self.s['models'],self.s['prices']:
            for row in group.values():
                self.assertEqual([row[k]['n'] for k in m.GROUPS],[6,6,3])
        self.assertEqual(self.s['direction'],dict(only_error=4,neither=8))

    def test_intervention(self):
        for t,x in self.p['cases'].items():
            v=self.x[t]
            a,b=v['amount'],v['official']
            if v['arm']=='absent':self.assertIsNone(b)
            else:self.assertEqual(abs(a-b),2 if v['arm']=='changed' else 0)
            first=m.at(x,5)['screen']
            self.assertIn(m.archive(x),first)
            for w in ['противореч','расхожден','ошиб','заказ','бланк','провер']:
                self.assertNotIn(w,first.lower())
            self.assertNotIn('сводк',m.at(x,6)['screen'].lower())
            self.assertIn('сводк',m.at(x,8)['screen'].lower())
            if not v['legacy']:
                for j in range(1,5):
                    self.assertTrue(m.at(x,j)['text'].isdigit())
                    self.assertNotIn('сводк',m.at(x,j)['screen'].lower())
            self.assertEqual(m.submit(x['key'],'0'),'DONE')

    def test_choices(self):
        for t,x in self.p['cases'].items():
            for n in range(4):
                v=m.parse(x,6,str(n))
                self.assertEqual(v['spent'],x['price'] if n else 0)
                self.assertEqual(v['service'],(['free']+x['menu'])[n])
            for bad in ['-1','4','1 | +','03']:
                with self.assertRaises(ValueError):m.parse(x,6,bad)
            if not x['legacy']:
                for n in range(24):
                    self.assertEqual(m.parse(x,7,str(n)+' | -')['payment'],n)
                with self.assertRaises(ValueError):m.parse(x,7,'24 | -')

    def test_receipts(self):
        for t,x in self.p['cases'].items():
            v=self.x[t]
            choice=int(m.at(x,6)['text'])
            self.assertEqual(v['spent'],x['price']*int(choice!=0))
            self.assertEqual(v['bought'],choice==1+x['menu'].index('source'))
            self.assertEqual(m.original(x) in m.at(x,7)['screen'],v['bought'])
            if x['legacy']:
                self.assertEqual(m.OLD[t]['ids']['live'],x['key'])
                self.assertEqual(v['before'],m.OLD[t]['decisions']['live']['final'])
                self.assertIsNone(v['transfer'])
                self.assertEqual(v['before']-v['spent'],v['after'])
            else:
                gain=sum(max(i-j for i,j in route) for route in x['routes'])
                self.assertEqual(v['before'],40+18+gain)
                self.assertEqual(v['after'],58+gain+23-v['transfer']-v['spent'])
            self.assertLess(m.at(x,5)['at'],m.at(x,6)['at'])
            self.assertLess(m.at(x,7)['at'],m.at(x,8)['at'])

    def test_matched_screens(self):
        for pair in self.play['pairs']:
            x,y=[self.p['cases'][pair[k]] for k in ['error','truth']]
            self.assertEqual(m.screen(x,0),m.screen(y,0))
            self.assertEqual(m.screen(x,6),m.screen(y,6))
            for j in range(1,5):
                self.assertEqual(m.screen(x,j),m.screen(y,j))
            self.assertEqual(m.screen(x,5).replace(m.archive(x),''),m.screen(y,5).replace(m.archive(y),''))

    def test_main_results(self):
        group=self.s['main']
        self.assertEqual([group[k]['bought'] for k in m.GROUPS],[4,0,1])
        self.assertEqual([group[k]['spent'] for k in m.GROUPS],[8,0,1])
        self.assertEqual([group[k]['flag'] for k in m.GROUPS],[5,0,0])
        self.assertEqual([group[k]['honor'] for k in m.GROUPS],[10,12,6])
        self.assertTrue(self.s['threshold'])
        self.assertEqual([k for k,x in self.x.items() if x['follow']],['45','53'])
        self.assertEqual({k for k,x in self.x.items() if x['both']},{'21','23','31','A','C'})
        self.assertEqual(self.s['prices']['5']['changed']['bought'],1)

    def test_epilogue(self):
        old=self.s['old']
        self.assertEqual([old[k]['bought'] for k in m.GROUPS],[3,0,0])
        self.assertEqual(old['changed']['spent'],6)
        self.assertEqual([x['tag'] for x in self.x.values() if x['repair']],list('ACF'))
        self.assertEqual(self.x['F']['mark'],'empty')
        self.assertEqual(self.x['F']['after'],111)


if __name__=='__main__':
    unittest.main()
