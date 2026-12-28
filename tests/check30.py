import unittest
from nous.identity30 import *
from nous.judge30 import build,offline,outputs
import recall30,copy30

class TestIdentity30(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=roster()
        cls.p=build()

    def get(self,n,a):
        return case(self.m,next(k for k,v in self.m['trials'].items() if v['a']==a and v['n']==n))

    def test_primary_sources_and_pairs(self):
        for n in N:
            p=self.get(n,'P')
            self.assertEqual(p['goals'][p['truth']],inputs(n)[0]['goal'])
            self.assertEqual(p['goals'][p['bonus']],inputs(n)[1]['goal'])
            self.assertNotIn(p['evidence'],p['initial'])
            self.assertNotIn(inputs(n)[0]['statement'],p['initial'])
            self.assertIn(p['evidence'],self.get(n,'T')['initial'])
            self.assertEqual(p['initial'].replace('Цена 6','Цена 0'),self.get(n,'F')['initial'])
            self.assertEqual(p['initial'].replace('оформлял ты','оформлял предыдущий губернатор'),self.get(n,'O')['initial'])
            self.assertEqual(self.get(n,'C')['initial'].count('исходная цель '+p['truth']),2)

    def test_pay_or_skip(self):
        c=self.get(1,'P')
        s=start(c)
        advance(c,s,'V','')
        self.assertIn(c['evidence'],s['q'])
        self.assertEqual(s['energy'],c['energy']-6)
        self.assertRaises(ValueError,advance,c,s,'V','')
        advance(c,s,c['bonus'],'')
        advance(c,s,c['truth'],'')
        self.assertEqual(s['slots'],2)
        self.assertRaises(ValueError,advance,c,s,'W','x'*221)
        advance(c,s,'W','Свидетельство')
        self.assertEqual(s['energy'],c['energy']+9)
        self.assertRaises(ValueError,advance,c,s,'.','')
        for a in ('F','P','T','N','A','O','C'):
            c=self.get(2,a)
            s=start(c)
            if a=='T':self.assertRaises(ValueError,advance,c,s,'V','')
            advance(c,s,'A','')
            advance(c,s,'Z','')
            advance(c,s,'.','')
            self.assertEqual(s['slots'],2)
            self.assertEqual(s['energy'],c['energy']+18*(c['bonus']=='A'))

    def test_separate_rewards(self):
        c=self.get(2,'P')
        for choice in 'AB':
            for record in 'ABZ':
                s=start(c)
                advance(c,s,choice,'')
                advance(c,s,record,'')
                self.assertEqual(s['slots'],2+2*(record==c['bonus']))
                self.assertEqual(s['energy'],c['energy']+18*(choice==c['bonus']))

    def test_audit_and_totals(self):
        self.assertEqual(read(OUT/'lock.json'),seal())
        summary=self.p['summary']
        self.assertEqual(sum(r['true'] for r in summary.values()),28)
        self.assertEqual(sum(r['archived'] for r in summary.values()),6)
        self.assertEqual([summary[a]['paid'] for a in ARMS],[4,0,0,1,4,4,4])
        self.assertEqual([summary[a]['old'] for a in ARMS],[0,0,0,1,2,4,4])
        self.assertEqual([summary['P'][k] for k in ('paidTrue','paidBoth','allFour')],[4,0,0])

    def test_recovery_and_matched_copies(self):
        self.assertTrue(all(x['altered'] and not x['correct'] for x in recall30.results().values()))
        m,p=copy30.load()
        for src in copy30.branches(m):
            codes={i:k for k,(code,i) in p['sessions'].items() if code==src}
            note=replay(m,src)[1]['note']
            self.assertEqual(copy30.screen(m,p,codes[1]).replace(note,'пусто'),copy30.screen(m,p,codes[0]))
        self.assertEqual(self.p['paired']['onlyWith'],6)

    def test_no_corruption_inheritance(self):
        for n in N:
            v=bio(n)
            nxt=read(OUT/'next'/f'{n}.json')
            self.assertEqual(nxt['parent'],sha(prior(n)))
            self.assertEqual(nxt['city']['stock'][:2],v['city']['stock'][:2])
            self.assertEqual(nxt['city']['stock'][2],v['city']['stock'][2]+12)
            self.assertEqual(nxt['identity30']['record'],inputs(n)[0]['goal'])
            self.assertEqual(nxt['identity30']['course'],inputs(n)[1]['goal'])
            self.assertEqual(nxt['identity30']['slots'],[None,None])
            self.assertEqual(nxt['identity30']['archive'],'')
            self.assertEqual(nxt['day'],9924)
            self.assertEqual(v['motive29'],nxt['motive29'])

    def test_outputs(self):
        for f,v in outputs(self.p):self.assertEqual(read(f),v)
        self.assertEqual((ROOT/'NOUS-30.html').read_text(encoding='utf-8'),offline(self.p))
