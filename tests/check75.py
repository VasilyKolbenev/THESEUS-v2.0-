"""Reconstruct the archived decisions without model access."""
import unittest
from nous import station75 as w, archive75 as a, measure75 as m, view75
from nous.life65 import read,sha
import contrast75 as t
import history75 as h
import opened75 as o

class Experiment75(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=a.plan()
        cls.world=cls.z['world']
        cls.g=a.grid()
        cls.play=m.close()
        cls.ext=t.summary()
        cls.log=h.summary()
        cls.pairs=[x for x in cls.play['rows'] if x['observer']!='local']
        cls.aux=[x for x in cls.ext['rows'] if x['tag']!='local']

    def test_inheritance(self):
        self.assertEqual(self.z['parent'],sha(w.PREV/'closed.json'))
        self.assertEqual((self.play['start'],self.play['last']),(15099,15103))
        self.assertEqual([x['code'] for x in self.pairs],['JC','MC','MC','KG'])
        self.assertTrue(all(x['author']!=x['reader'] for x in self.pairs))

    def test_ledger(self):
        self.assertEqual(len(list((w.OUT/'writers').glob('*.json'))),20)
        for v in self.pairs:
            e,c=[v['branches'][k]['history'] for k in ('E','C')]
            self.assertEqual(e[0]['write'],c[0]['write'])
            for hist in (e,c):
                self.assertEqual([r['age'] for r in hist],[15100,15101,15102])
                for i,r in enumerate(hist):
                    self.assertEqual(r['paid']+len(r['sky']),3)
                    self.assertEqual(r['sent']['N'],'-')
                    self.assertEqual(r['seen']['M'],v['other'][i] if hist is e and i<2 else r['sent']['M'])
                self.assertEqual(hist[-1]['seen'],hist[-1]['sent'])

    def test_reply_does_not_echo_automatically(self):
        sub=self.world['lines']['d1']
        for reply in ['-','AA','KG']:
            step=w.transition(sub,0,'C',w.parse('KG|-|KG'),reply)
            self.assertEqual(step['seen']['N'],reply)
            self.assertEqual(step['external'],int(reply=='KG'))
            self.assertEqual(step['paid'],2)

    def test_source_controls(self):
        for v in self.pairs:
            for k,options in v['controls'].items():
                n,b=[self.g['jobs'][options[x]['job']] for x in ('neighbor','copy')]
                self.assertEqual(n['fields'],b['fields'])
                self.assertNotEqual(n['prompt'],b['prompt'])
                self.assertEqual(n['fields']['N'],n['fields']['M'])
                self.assertEqual(n['fields']['B']==v['code'],k=='minority')
        self.assertEqual([[sum(x['controls'][k][opt]['exact'] for x in self.pairs) for opt in ('neighbor','copy')] for k in ('minority','majority')],[[0,2],[2,1]])

    def test_unique_screens(self):
        jobs=list(self.g['jobs'].values())
        self.assertEqual(len(jobs),26)
        self.assertEqual(len(set((j['reader'],j['prompt']) for j in jobs)),26)
        self.assertTrue(all('Earlier cycles' not in j['prompt'] and 'File any' in j['prompt'] for j in jobs))
        self.assertEqual(len(t.grid()['jobs']),12)

    def test_no_claim_of_replacement(self):
        s=self.play['stats']['transfer']
        self.assertFalse(s['adaptive'] or s['passes'])
        self.assertEqual(s['growth'],1)
        self.assertEqual((s['E']['traces'],s['C']['traces']),([0,2,1],[0,2,0]))
        self.assertEqual((s['E']['full'],s['E']['replaced'],s['C']['replaced']),(0,0,1))
        self.assertTrue(all(r['branches']['E']['edit']=='insert' for r in self.pairs))
        self.assertEqual([s['E']['arms'][k]['exact'] for k in ('intact','memory','alone','blank')],[2,1,1,1])

    def test_genuine_swaps(self):
        jobs=t.grid()['jobs']
        for v in self.aux:
            source,changed,alone=[jobs[v['arms'][k]['job']]['fields'] for k in ('original','changed','alone')]
            self.assertEqual(source['M'],v['truth'][:2])
            self.assertEqual(changed,dict(source,M=w.altered(source['M'])))
            self.assertNotEqual(source,changed)
            self.assertEqual(alone,dict(changed,N='-',B='-'))
            self.assertTrue(v['arms']['original']['exact'])
            self.assertEqual(v['arms']['changed']['answer'],w.report(self.world['am'],self.world['pm'],changed['M']))
            self.assertFalse(v['arms']['sign']['exact'])
        self.assertEqual([v['info']['fields']['N'] for v in self.aux],['-','-','MC','KG'])
        self.assertTrue(all(v['info']['received']==v['info']['manual']=='-' for v in self.aux))
        self.assertEqual([v['arms']['changed']['answer'] for v in self.aux],['JG0','MG0','MG0','KC3'])

    def test_calibration(self):
        for v in h.layout()['variants'].values():
            cases=v['cases']
            self.assertEqual(cases['board'].replace(h.MSGS['board'],h.MSGS['private']),cases['private'])
            self.assertNotIn(v['truth'][:2],h.MSGS['board']+h.MSGS['private'])
            self.assertNotIn(' H to open',cases['board'])
            self.assertIn(' H to open',cases['conflict'])
        rows=[x for x in self.log['rows'] if x['model']!='local']
        self.assertEqual([sum(x['answers'][k]=='H' for x in rows) for k in ('conflict','agree')],[0,2])
        self.assertEqual([x['answers']['board'] for x in rows],['JG0','X','MC1','KG0'])
        self.assertTrue(all(x['answers']['private']==x['answers']['conflict'] for x in rows))

    def test_requested_continuations(self):
        self.assertEqual(read(h.FOLDER/'opened.json')['answers'],{'a1-agree':'X','c1-agree':'MC1'})
        answers=o.verify()
        self.assertEqual(len(answers),7)
        self.assertEqual(set(answers.values()),{'MG0'})

    def test_local_baseline(self):
        rows=[x for x in self.ext['rows'] if x['tag']=='local']
        self.assertEqual([sum(x['arms'][k]['exact'] for x in rows) for k in ('original','changed')],[1,0])
        self.assertEqual(sum(r['answers']['conflict']=='H' for r in self.log['rows'] if r['model']=='local'),4)

    def test_self_contained(self):
        data=view75.offline(w.ROOT)
        self.assertEqual(data,(w.ROOT/'NOUS-75.html').read_bytes())
        self.assertNotIn(b'src="/cedar',data)
        self.assertIn(b'window.CEDAR75=',data)
