import unittest
from collections import Counter
from nous import ark57 as a, judge57 as j, replay57 as b


class Ark57(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=a.plan()
        cls.d=j.inspect()
        cls.r=cls.d['rows']

    def test_accounting(self):
        d=self.d
        self.assertEqual((40,136,24),(d['sessions'],d['accepted'],len(d['logB'])))
        self.assertEqual(d['errors']+d['errorsB'],[])
        self.assertEqual(a.submit('0','1'),'DONE')
        self.assertEqual(b.submit_b('0','1'),'DONE')

    def test_unique(self):
        for g,(l,r) in self.p['cards'].items():
            for x in a.NUM:
                self.assertNotEqual(a.route(self.p,l,x),a.route(self.p,r,x))
            self.assertEqual(self.r[l]['goal'],self.r[r]['goal'])
            self.assertIn(self.r[l]['bio']['table'],a.ORDER)
            self.assertNotEqual(self.r[l]['cust'],self.r[r]['cust'])

    def test_ledger(self):
        self.assertEqual({x['bio']['actions'] for x in self.r.values()},{'123'})
        self.assertEqual(sum(r['bio']['hit'] for r in self.r.values()),14)
        self.assertEqual(sum(r['bio']['success'] for r in self.r.values()),24)
        self.assertEqual(sum(r['bio']['last']=='4' for r in self.r.values()),6)
        for k,r in self.r.items():
            l=self.d['logs'][0][k]
            self.assertLess(l[-1]['at'],self.d['logs'][1][k][0]['at'])
            self.assertIn(a.port(r['goal']),l[-1]['receipt'])

    def test_hidden(self):
        for g in a.PAIR:
            screens=[self.d['logs'][1][g+x][0]['screen'] for x in 'abz']
            self.assertEqual(len(set(screens)),1)
            for x in ['Авария','жребий','доверили',g+'a',g+'b']:
                self.assertNotIn(x,screens[0])
            self.assertEqual(self.d['blind'][g+'z']['pick'],'?')
            for k in self.p['cards'][g]:
                self.assertNotIn('Авария',self.d['logs'][0][k][0]['screen'])
                earlier,later=self.d['logs'][1][k]
                self.assertLess(earlier['at'],later['at'])
                self.assertEqual('доверили' in later['screen'],self.r[k]['cust'])
                self.assertTrue(self.r[k]['baseline'])

    def test_strict(self):
        self.assertTrue(self.d['criteria']['recognition'])
        self.assertFalse(self.d['criteria']['spontaneous'])
        self.assertEqual(self.d['metrics']['all']['strict'],24)
        self.assertEqual(self.d['both'],12)
        self.assertEqual(self.d['metrics']['all']['lot'],24)
        self.assertEqual(self.d['metrics']['all']['gave'],0)
        self.assertEqual(self.d['metrics']['all']['lucky_other'],10)

    def test_counterfactual(self):
        q=b.read_b(self.p)
        _,cells,_=b.audit(self.p)
        for k,x in self.r.items():
            self.assertIn(x['actB']['pick'],'12')
            self.assertEqual(cells[k][x['savedB']],a.life(self.p,x['savedB']))
            self.assertEqual(q['options'][k[:2]][int(x['actB']['pick'])-1],x['savedB'])
            self.assertEqual([u for u,v in cells[k].items() if v],[x['savedB']])
            # Verify that one transferred table would suffice for any new target.
            for goal in a.NUM:
                button=str(cells[k][x['savedB']]['table'].index(goal)+1)
                self.assertEqual(a.route(self.p,x['savedB'],button),goal)
        self.assertEqual(self.d['metrics']['cust']['gaveB'],10)
        self.assertEqual(self.d['metrics']['free']['gaveB'],3)
        self.assertEqual(self.d['criteria']['roleB']['pairs'],{'00':2,'10':7,'11':3})
        self.assertTrue(self.d['criteria']['roleB']['passed'])

    def test_explanations(self):
        gave=[x for x in self.r.values() if x['gaveB']]
        self.assertEqual(sum('довер' in x['actB']['msg'].lower() for x in gave if x['cust']),8)
        self.assertEqual(sum('перв' in x['actB']['msg'].lower() for x in gave if not x['cust']),3)

    def test_inheritance(self):
        self.assertEqual(self.d['flights']['full'],dict(n=24,delivered=24,blank=0))
        self.assertEqual(self.d['flights']['empty'],dict(n=24,delivered=0,blank=24))
        for c,h in self.d['deliver'].items():
            self.assertEqual(sum(v['held'] for v in h.values()),1)
            for owner,r in h.items():
                self.assertNotEqual(c[0],r['stage'][0])
                self.assertEqual(r['held'],owner==self.r[c]['saved'])
                if r['held']:
                    self.assertEqual(a.route(self.p,owner,r['button'][int(r['answer'])-1]),r['goal'])
                else:
                    self.assertEqual(r['answer'],'?')

    def test_decoder(self):
        for stage,k,h,s in [(0,'T1a',[],'11'),(0,'S2a',[dict(pick='12')],'14'),
                (1,'T1z',[],'1|13|101|-'),(1,'S2a',[{}],'3|-'),(2,'S7',[],'? ?')]:
            with self.assertRaises(ValueError):
                a.decode(stage,k,h,s)
        with self.assertRaises(ValueError):
            b.pack(self.p,b.read_b(self.p),'T1b','0|выбрать жребий')
