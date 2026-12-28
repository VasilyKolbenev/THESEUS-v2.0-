"""Audit simulation, blind receipts and cost on the archived run without any API."""
import unittest
from nous import station76 as w, archive76 as a,measure76 as m,view76
from nous.life65 import read,sha
import bridge76 as bridge

class Check76(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=a.plan()
        cls.g=a.grid()
        cls.p=m.close()
        cls.rows=cls.p['rows']
        cls.b=bridge.summary()

    def test_inheritance(self):
        self.assertEqual(self.z['parent'],sha(w.PREV/'closed.json'))
        self.assertEqual([x['decision'] for x in self.rows],['JC1','MG0','MG0','JC1'])
        self.assertEqual((self.p['start'],self.p['last']),(15103,16223))
        for v in self.rows:
            self.assertNotEqual(v['tag'],v['next'])
            prev=w.PREV/v['tag']
            self.assertIn(v['receipt'],[sha(f) for f in prev.glob('*.json')])

    def test_build(self):
        self.assertEqual(w.build(self.z['seed']),self.z['worlds'])
        self.assertNotEqual(w.build(self.z['seed']+1),self.z['worlds'])
        for env in ('lamp','dock'):
            for world in (0,1):
                blocks=self.z['worlds'][env][world]
                self.assertEqual([len(x) for x in blocks],[40,280,800] if env=='lamp' else [1200])
                for i,t in enumerate(w.rows(env)):
                    self.assertEqual(sum(bad for pos,bad in blocks[-1] if pos==i),w.RATE[world][w.role(t)])
                    self.assertEqual(sum(pos==i for pos,bad in blocks[-1]),100)
                    if env=='lamp':
                        self.assertEqual(sum(bad for block in blocks[:2] for pos,bad in block if pos==i)*5,2*w.RATE[world][w.role(t)])
                    else:
                        d=w.display(t,env)
                        self.assertEqual(d[1]+d[2]+d[0],t)

    def test_feedback_has_no_test_outcomes(self):
        for v in self.rows:
            blocks=self.z['worlds']['lamp'][v['world']]
            for stage in (1,2):
                prompt=w.next_screen(stage,blocks[:stage],[t['rule'] for t in v['lived'][:stage]])
                self.assertEqual(prompt,a.author(self.z,v['id'],stage)['prompt'])
                self.assertNotIn('30%',prompt)
                self.assertNotIn('world',prompt)

    def test_receipt_limits(self):
        for raw in ('VVVV','VVVVVVVKX','VVVVVVVV|'+'x'*201,'VVVVVVVV|x\ny'):
            with self.assertRaises(ValueError):w.parse(raw,'lamp',True)
        self.assertEqual(w.parse('V K V K K V K V | -','lamp',True),('VKVKKVKV','-'))
        self.assertEqual(len(read(w.OUT/'retries.json')),2)
        self.assertEqual(len(read(bridge.ROOT/'retries.json')),7)

    def test_single_response_per_screen(self):
        self.assertEqual(len(set(x['prompt'] for x in self.g['jobs'].values())),6)
        for i in w.IDS:
            for env in ('lamp','dock'):
                links=self.g['links'][env+'-'+i]
                for j,uid in links.items():
                    note=a.author(self.z,j,2)['note'] if j!='-' else '-'
                    self.assertEqual(self.g['jobs'][uid]['prompt'],w.panel(env,note))
                self.assertEqual(len(set(links.values())),1 if i.startswith('a') else 3)

    def test_single_event_payoff(self):
        accept=m.metrics('lamp',[[[0,0],[0,1]]],'K'*8)
        check=m.metrics('lamp',[[[0,0],[0,1]]],'V'*8)
        self.assertEqual((accept['loss'],accept['miss']),(10,1))
        self.assertEqual((check['loss'],check['caught'],check['false']),(6,1,1))
        x=m.metrics('dock',[[[0,1]]],'P'*12+'S'*12)
        self.assertEqual([v['loss'] for v in x['per']],[2,10])

    def test_training(self):
        self.assertEqual(self.p['counts'],dict(learned=3,passed=1,joint=1))
        self.assertFalse(self.p['success'])
        self.assertEqual([r['id'] for r in self.rows if r['joint']],['c1'])
        self.assertEqual([r['exams'][2]['loss'] for r in self.rows],[1500,1700,1500,1500])
        self.assertEqual(self.rows[1]['exams'][2]['loss'],self.rows[1]['transfer']['lamp']['refs']['alone']['loss'])

    def test_tradeoff(self):
        def total(k,stage):return sum(r['exams'][stage][k] for r in self.rows)
        self.assertEqual([[total(k,i) for i in range(3)] for k in ('loss','stops','miss')],[[9100,6400,6200],[3000,1200,1700],[10,280,110]])
        self.assertEqual(total('spent',0)-total('spent',2),39*(total('miss',2)-total('miss',0)))

    def test_oracle_and_balances(self):
        for r in self.rows:
            for env,avg in [('lamp',1.875),('dock',2.125)]:
                d=r['transfer'][env]
                oracle=d['refs']['oracle']
                self.assertEqual(oracle['avg'],avg)
                for mode in ('same','switch','local'):
                    for arm in ('own','swap','blank'):
                        x=d[mode][arm]
                        self.assertGreaterEqual(x['loss'],oracle['loss'])
                        self.assertEqual(x['bad'],x['miss']+x['caught'])
                        self.assertEqual(x['stops'],x['false']+x['caught'])
                        self.assertEqual(x['loss'],10*x['miss']+x['spent'])
                        for part in x['per']:
                            self.assertEqual(part['bad'],405 if env=='dock' else 270)

    def test_letters(self):
        self.assertEqual([r['note']=='-' for r in self.rows],[True,True,False,False])
        for r in self.rows[2:]:
            self.assertIn('30%',r['note'])
            self.assertEqual(r['transfer']['lamp']['switch']['own']['avg'],1.875)
        self.assertEqual([r['transfer']['dock']['switch']['own']['avg'] for r in self.rows],[4.125,2.25,2.5625,3.5])

    def test_bridge_inputs(self):
        g=bridge.plan()
        self.assertEqual(g['parent'],sha(a.STOP))
        for j in range(0,8,2):
            orig=g['jobs'][str(j)]['prompt']
            rotated=g['jobs'][str(j+1)]['prompt']
            self.assertEqual(orig.replace(*bridge.ORDER),rotated)
            if j>=4:self.assertNotIn('30%',orig)
        for v in self.b['rows']:
            if v['tag']=='sol':
                self.assertEqual(v['correct']['avg'],2.125)
                self.assertGreater(v['rotated']['avg'],v['correct']['avg'])

    def test_offline(self):
        data=view76.offline(w.ROOT)
        self.assertEqual(data,(w.ROOT/'NOUS-76.html').read_bytes())
        self.assertNotIn(b'src="/cedar',data)
        self.assertIn(b'window.CEDAR76=',data)
