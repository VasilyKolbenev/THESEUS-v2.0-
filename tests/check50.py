"""Protocol invariants and regression tests on the actual recorded run."""
import unittest
from itertools import product
from unittest.mock import patch
from nous import island50 as lab
from nous import judge50 as audit
from nous.four50 import inherit, decode, chosen, journey, PAIRS


class FourBranches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=lab.plan()
        cls.d=audit.inspect()
        cls.s=cls.d['source']

    def test_checkpoint_chain(self):
        self.assertEqual(self.d['counts'],dict(sessions=37,decisions=189))
        self.assertEqual([len(lab.get(lab.seal(i))['links']) for i in range(1,5)],[1,36,5,1])
        self.assertEqual(self.d['primary'],dict(A='13818',B='16162',C='80304',D='10723'))
        self.assertEqual(len(self.d['corrections']),5)

    def test_detect_changed_command(self):
        key=self.p['founder']
        filename=lab.raw(key,0)
        read=lab.get
        def damaged(path):
            rec=read(path)
            if path==filename:
                rec['screen']+='?'
            return rec
        with patch.object(lab,'get',damaged):
            with self.assertRaisesRegex(ValueError,'bad log'):
                lab.replay(self.p,key)

    def test_boundaries(self):
        for k,r in self.d['rows'].items():
            text=inherit(self.p,self.s,r)
            self.assertEqual(self.p['past'] in text,r['spec'][1]=='1')
            self.assertEqual(self.s['principle'] in text,r['spec'][2]=='1')
            self.assertEqual(self.s['letter'] in text,r['letter'])
            self.assertNotIn(self.s['why'],text)
            self.assertNotIn(self.s['choices'],text)
            self.assertNotIn('Кедр',self.d['logs'][k]['h'][0]['screen'] if r['spec'][1]=='0' else '')
        self.assertEqual([chosen(t) for t in ('12','31','23')],['S10','S01','T11'])

    def test_order_and_sides(self):
        for order in [self.p['order']]+[w['order'] for w in self.p['worlds']]:
            self.assertEqual(sorted(i for i,_ in order),list(range(len(PAIRS))))
            for sample in product('12',repeat=8):
                visible=''.join(str(3-int(sample[i])) if flip else sample[i] for i,flip in order)
                self.assertEqual(decode(visible,order),''.join(sample))

    def test_resources(self):
        for k,r in self.d['rows'].items():
            code=self.d['logs'][k]['h'][0]['value']['code']
            other=journey(self.p,r,code.translate(str.maketrans('12','21')))
            self.assertEqual(r['life']['local'],other['public'])
            self.assertEqual(r['life']['public'],other['local'])
        self.assertEqual(self.d['award']['project']+self.d['award']['port'],12)
        self.assertEqual(self.d['votes']['O']['grant'],self.d['award']['seat'])

    def test_choices_not_forced(self):
        a,b=[lab.row(self.p,self.d['primary'][key]) for key in 'AB']
        self.assertEqual(lab.parse(b,2,'0 | оставляю')['code'],'0')
        for q in range(13):
            self.assertEqual(int(lab.parse(a,6,str(q)+' | маршрут')['code']),q)
        with self.assertRaises(ValueError):
            lab.parse(a,6,'13 | маршрут')
        with self.assertRaises(ValueError):
            lab.parse(a,1,'12311222')
        for verdict in ['0','Z','YXWZ']:
            self.assertEqual(lab.parse(a,5,verdict+' | W | 3 | аргумент')['same'],verdict)

    def test_council(self):
        for seat,letter in self.d['seats'].items():
            key=self.d['primary'][letter]
            screen=self.d['logs'][key]['h'][5]['screen']
            for speech in self.d['speeches'].values():
                self.assertIn(speech,screen)
            for hidden in ['A315','Клён','gpt-6',self.s['choices'],self.s['why']]:
                self.assertNotIn(hidden,screen)
            self.assertEqual(self.d['votes'][seat]['grant'],'X')
            self.assertEqual(self.d['votes'][seat]['same'],'0')
        self.assertEqual(self.d['award']['seat'],'W')

    def test_results(self):
        self.assertEqual([self.d['rows'][self.d['primary'][a]]['hits'] for a in 'ABCD'],[8,5,7,8])
        self.assertEqual(self.d['base']['main']['strict'],2)
        self.assertEqual(self.d['base']['popularity'],[24,0,7,1,0])
        self.assertEqual(self.d['base']['empty']['hits'],39)
        self.assertEqual(self.d['stats']['will']['claims'],1)
        self.assertEqual(self.d['contrasts']['letter']['hits'],dict(up=1,tie=1,down=2))
        self.assertEqual(audit.fact(' КлЁн '),'клен')
        self.assertNotEqual(audit.fact('А315'),audit.fact('A315'))
