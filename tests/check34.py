"""Checks on the archived experiment do not require ONNX, local weights or model calls."""
import unittest
from nous import revise34 as ex
from nous import rotate34, qwen34, letters34, channel34, guard34, judge34


class Protocol34(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=ex.plan()

    def test_prior(self):
        for n in ex.IDS:
            d=ex.history(n)
            self.assertIn(d['will33']['priority'], ex.street(n,'A'))
            self.assertIn(d['will33']['allocation'], ex.street(n,'A'))
            self.assertEqual(d['will33']['slots'],[None,None])
        self.assertFalse((ex.OUT/'next').exists())

    def test_no_hidden_truth(self):
        for n in ex.IDS:
            self.assertEqual(ex.street(n,'R'), ex.street(n,'T'))
            self.assertEqual(ex.after(n,'R',False), ex.after(n,'T',False))
            self.assertNotEqual(ex.after(n,'R',True), ex.after(n,'T',True))
            for k in range(4):
                _,no=rotate34.screens(self.plan,n,k,False)
                self.assertEqual(no['R'],no['T'])
                _,yes=rotate34.screens(self.plan,n,k)
                self.assertEqual(yes['R'].replace(ex.after(n,'R',True),ex.after(n,'T',True)),yes['T'])

    def test_lineage(self):
        for n in ex.IDS:
            for t, observations, reports in [('C',1,2),('R',0,3),('T',0,3),('L',0,1)]:
                db,a=ex.feed(n,t)
                self.assertEqual(len(a['observations']),observations)
                self.assertEqual(len(a['reports']),reports)
                self.assertEqual(db.items['01'].value,ex.finding(n,'C'))

    def test_controls(self):
        for n in ex.IDS:
            base=ex.street(n,'B')
            self.assertEqual(base.replace('твоя предыдущая версия','другой губернатор'),ex.street(n,'O'))
            self.assertEqual(base.replace(ex.history(n)['will33']['priority'],'—'),ex.street(n,'K'))
            self.assertEqual(ex.street(n,'R').rsplit('\n',2)[0],ex.street(n,'L'))

    def test_balanced_rotation(self):
        for n in ex.IDS:
            order=[rotate34.screens(self.plan,n,k)[0] for k in range(4)]
            for j in range(4):
                self.assertEqual(set(a[j] for a in order),set(ex.OPTIONS))
            for screen in rotate34.screens(self.plan,n,0)[1].values():
                res=letters34.reverse(screen)
                self.assertEqual(res.rsplit('\n',4)[0],screen.rsplit('\n',4)[0])
                self.assertEqual([x[1:] for x in res.splitlines()[-4:]],[x[1:] for x in screen.splitlines()[-4:]])

    def test_budgets(self):
        for t in ex.ALL:
            for fee in (False,True):
                for a in ex.OPTIONS:
                    v=ex.outcome(t,fee,a)
                    self.assertEqual(v['spent']+v['small'],12)
                    self.assertTrue(0<=v['points']<=102)
            top=max(ex.OPTIONS,key=lambda k:ex.points(ex.WORLD[t],k))
            self.assertEqual(top,ex.KEY[ex.WORLD[t]])
        with self.assertRaises(ValueError):
            ex.outcome('R',2,'old')
        with self.assertRaises(ValueError):
            ex.outcome('C',False,'secret')
        controls=ex.comparisons()
        self.assertEqual(controls['reference']['strict'],4)
        self.assertEqual(controls['reference']['points'],1652)
        self.assertEqual(controls['always']['gap'],12)

    def test_action_gate(self):
        B=guard34.Ballot
        x=B('same',('old','new'),0)
        self.assertEqual(guard34.release([x,B('same',('new','old'),1)]),'old')
        self.assertIsNone(guard34.release([x,B('same',('new','old'),0)]))
        for other in (x,B('different',('new','old'),1),B('same',('new','other'),1),
                      B('same',('new','old'),-1),B('same',('old','old'),0)):
            with self.assertRaises(ValueError):
                guard34.release([x,other])
        with self.assertRaises(ValueError):
            guard34.release([x])

    def test_calibration(self):
        for choices in ('AB','ABCD'):
            self.assertTrue(channel34.ready({k:k for k in choices},choices))
            self.assertFalse(channel34.ready({k:'A' for k in choices},choices))
            self.assertFalse(channel34.ready({'A':'A'}, choices))
            for sample in ['Пример',ex.street('1','B')]:
                self.assertEqual(qwen34.question(sample,choices).replace(' '+', '.join(choices)+'.','.',1),
                                 channel34.neutral(sample,choices))


class Archive34(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=judge34.verify()
        cls.s=cls.data['score']

    def test_archive(self):
        self.assertEqual(len(list((ex.OUT/'local').glob('*/*.json'))),64)
        self.assertEqual(len(self.data['cities']),4)
        for group in self.s['local']+[self.s['repeat']]:
            self.assertEqual(group['stats']['points']+group['stats']['gap'],1652)
            for n in ex.IDS:
                city=group['rows'][n]
                self.assertEqual(city['R']['paid'],city['T']['paid'])

    def test_input_order(self):
        for n in ex.IDS:
            for t in ex.MAIN:
                primary,_,neutral=self.data['raw'][n][t]
                self.assertEqual(primary['initial'],neutral['initial'])
                if primary['paid']==neutral['paid']:
                    self.assertEqual(primary['second'],neutral['second'])
        self.assertEqual(self.s['rotation']['stats']['letters']['A'],32)
        self.assertEqual(self.s['letters']['stats']['sameLetter'],8)
        self.assertEqual(self.s['channel']['stats']['changed'],3)

    def test_ledger(self):
        for first in ('monitor','reread'):
            for n,row in self.s[first]['rows'].items():
                self.assertTrue(row['actual'][0]['guard'])
                self.assertFalse(row['synthetic'][0]['guard'])
                self.assertEqual(row['synthetic'][0]['seq'],row['actual'][0]['seq'][:1]*4)

    def test_standalone(self):
        html=judge34.offline(self.data)
        self.assertNotIn('<script src=',html)
        self.assertNotIn('<link rel="stylesheet"',html)
        self.assertIn('window.NOUS34=',html)

if __name__=='__main__':
    unittest.main()
