import unittest
from random import Random
from unittest.mock import patch
from nous import bay51 as exp
from nous import judge51 as audit
from nous.evidence51 import Evidence,frontier


class Relay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=exp.plan()
        cls.d=audit.inspect()

    def test_inheritance(self):
        self.assertEqual(self.p['source'],exp.recover())
        self.assertEqual(len(self.d['logs']),14)
        self.assertEqual(self.d['accepted'],30)
        self.assertEqual(self.d['rejected'],1)
        for t,k in self.p['team'].items():
            before=exp.panel(self.p,k,0)
            for role,fragment in self.p['source']['pieces'].items():
                self.assertEqual(fragment in before,role==t)
            self.assertNotIn(self.d['source']['goal'],before)
            self.assertNotIn('заслонка',exp.panel(self.p,k,1))

    def test_design(self):
        for seed in range(90):
            s=exp.design(Random(seed))
            self.assertEqual(exp.observations(s),exp.observations(s,'mirror'))
            self.assertEqual(len({tuple(x) for seq in s['future'] for x in seq}),16)
            for i in [0,1]:
                a=audit.target(s,i)
                b=audit.target(s,i,'mirror')
                self.assertEqual(a.count('1'),4)
                self.assertEqual(audit.grade(a,b)['score'],4)
            for i,rec in enumerate(s['train'],1):
                for code in ('S','G','D','1','2','3','4'):
                    if str(rec[1]+1)==code:
                        continue
                    a=exp.probe(s,str(i)+code,0)
                    self.assertEqual(sum(m!=n for m,n in zip(a['x'],rec)),1)
                    self.assertEqual(a['y']>=50,bool(exp.outcome(s,a['x'])))

    def test_probes(self):
        self.assertIsNone(exp.probe(self.p['world'],'0',0))
        self.assertEqual(exp.parse(self.p,3,'0 | 00000000 | -')['probe'],'0')
        for s in ['13 | 00000000 | -','15 | 00000000 | -','1I | 00000000 | -','11 | 22200000 | -']:
            with self.assertRaises(ValueError):
                exp.parse(self.p,3,s)
        with self.assertRaises(ValueError):
            exp.parse(self.p,4,'11001000 | a | 0111 0000 | b')

    def test_blind_controls(self):
        d=self.d
        self.assertEqual(d['other'],'01110001')
        for arm,pair in d['controls'].items():
            screens=[d['logs'][m['key']][0]['screen'] for m in pair.values()]
            self.assertEqual(*screens)
            for s in screens:
                self.assertNotIn(d['key'],s)
                self.assertNotIn(d['second'],s)
                self.assertEqual('Журналы рейсов' in s,arm in ['static','actual','mirror'])
                self.assertEqual('Проверочные опыты' in s,arm in ['actual','mirror'])
                self.assertEqual('Полученные сообщения' in s,arm=='mail')
                self.assertNotIn('мир сравнения',s.lower())
            for key,seq in d['logs'].items():
                if len(seq)==5:
                    self.assertNotIn(seq[3]['value']['say'],screens[0])

    def test_votes(self):
        self.assertEqual(audit.majority(['00000000','11111111']*2),'·'*8)
        self.assertEqual(audit.grade('·'*8,'11111111')['score'],0)
        self.assertEqual([x['score'] for x in self.d['votes']],[2,4,8])
        self.assertEqual(self.d['recovery'],[0,4])
        self.assertTrue(self.d['transfer'])
        self.assertEqual(self.d['distinct'],4)
        for m in self.d['members'].values():
            self.assertEqual([x['score'] for x in m['estimates']],[4,4,8])

    def test_evidence(self):
        data=frontier(self.d)
        self.assertEqual([s['compatible'] for s in data['steps']],[256,32,4,1])
        self.assertEqual(data['unseen'],[[3,4,6],[1,4]])
        ledger=Evidence()
        ledger.add([1,1,1,0],0,'a')
        ledger.add([1,1,1,0],0,'b')
        self.assertEqual(ledger.snapshot()['observed'],1)
        with self.assertRaises(ValueError):
            ledger.add([2,1,1,0],1,'c')

    def test_tampering(self):
        k=self.p['team']['D']
        path=exp.raw(k,3)
        orig=exp.get
        def damaged(f):
            v=orig(f)
            if f==path:
                v['screen']+='!'
            return v
        with patch.object(exp,'get',damaged):
            with self.assertRaisesRegex(ValueError,'replay'):
                exp.check(self.p,k,3)
