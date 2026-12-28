from pathlib import Path
import tempfile
from unittest import TestCase
from collections import Counter
from copy import deepcopy
from nous import cedar66 as m, inquiry66 as student, apparatus66 as world, view66, repeat66, pool66

class Check66(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.play=m.reproduce()
        cls.rows=cls.play['rows']
        cls.g=cls.play['summary']
        cls.plan=m.plan()

    def test_inheritance(self):
        ck=m.check_parent()
        self.assertEqual((ck['state']['age'],ck['state']['clock']),(168,168))
        start=m.migrated(ck)
        self.assertEqual(self.rows[0]['prior'],m.digest(start))
        self.assertEqual(self.rows[0]['parent'],ck['parent'])
        self.assertEqual(self.rows[0]['earned'],int(ck['state']['queue']['value']==ck['receipt']))
        start.pop('inquiry')
        self.assertEqual(start,ck['state'])
        self.assertEqual(m.read(m.snapshot(360))['state']['model'],start['model'])

    def test_continuous(self):
        ck=m.check_parent()
        state=m.migrated(ck)
        parent,receipt=ck['parent'],ck['receipt']
        for original in self.rows:
            day,receipt=m.tick(state,original['spec'],parent,receipt)
            self.assertEqual(original,day)
            parent=m.digest(day)
        self.assertEqual(parent,self.play['head'])
        self.assertEqual((state['age'],state['settled'],state['clock']),(360,359,360))
        self.assertEqual(m.read(m.snapshot(360)),m.old.checkpoint(state,receipt,parent))

    def test_blind_inputs_and_precommitments(self):
        for row in self.rows:
            pub=row['public']
            self.assertEqual(set(pub),{'rows','read','order','alert','base','timing'})
            pre=m.read(m.OUT/'before'/('%05d.json'%row['i']))
            self.assertEqual(m.digest([pre['prior'],pub,pre['policy']]),row['commitment'])
            self.assertEqual(pre['policy'],row['policy'])
            self.assertEqual(pre['public'],pub)
            orig=row['spec']
            for bit in (True,False):
                a,k=world.apparatus(dict(orig,live=bit),pub['rows'][0][0])
                self.assertEqual(a,pub)
                self.assertEqual(k,row['key'])
            self.assertNotEqual(row['paired']['0']['owner'],row['paired']['1']['owner'])
            for ctrl in ('old','muted','yoke'):
                self.assertEqual(row['paired']['0'][ctrl]['station'],row['paired']['1'][ctrl]['station'])

    def test_cost_and_use(self):
        balance=m.check_parent()['state']['credits']
        for row in self.rows:
            actual=row['actual']
            self.assertEqual(actual,row['paired'][str(int(row['spec']['live']))]['actual'])
            self.assertEqual(actual['fee'],0 if row['policy']['tool']=='skip' else .2)
            self.assertLessEqual(len(actual['checks']),2)
            balance+=actual['hit']+row['earned']-.12*len(actual['checks'])-actual['fee']
            self.assertAlmostEqual(row['credits'],balance)
            for bit,z in row['paired'].items():
                h=world.hidden(row['spec'],row['key'],row['public'],bit=='1')
                for which in m.VARIANTS:
                    q=z[which]
                    self.assertEqual(q['hit'],sum(x==y for x,y in zip(q['moves'],h['truth'],strict=True)))
                    self.assertEqual(q['archive'],1-h['miss'][q['keep']][1])
                    self.assertAlmostEqual(q['net'],q['hit']+q['archive']-.12*q['tests']-q['fee'])
        for a,b in zip(self.rows,self.rows[1:]):
            self.assertEqual(a['actual']['archive'],b['earned'])

    def test_design(self):
        for j in range(0,len(self.rows),8):
            cells=Counter((q['spec']['live'],q['spec']['mode']) for q in self.rows[j:j+8])
            self.assertEqual(cells,Counter((k,c) for k in (False,True) for c in 'NWVM'))
        for start,end in ((232,264),(328,360)):
            self.assertEqual(m.read(m.snapshot(start))['state']['inquiry'],m.read(m.snapshot(end))['state']['inquiry'])
        for k in ('port','lag'):self.assertNotEqual(self.rows[0]['spec'][k],self.rows[-1]['spec'][k])

    def test_effects(self):
        for row in self.rows:
            spec,p=row['spec'],row['policy']
            reply=row['locked']
            if p['tool'].startswith(spec['port']):
                self.assertEqual(reply['tape']['effect'],0)
                self.assertEqual(reply['live']['effect'],p['shift'])
            else:self.assertEqual(reply['live'],reply['tape'])

    def test_preexisting_state(self):
        q=self.g['intro']
        self.assertEqual((q['day'],q['early']['tool'],q['late']['tool']),(170,'skip','A0'))
        # Change only the diary at the same clock, without changing the prior rule.
        s=m.check_parent()
        panel=self.rows[1]['public']
        ablate=deepcopy(s)
        ablate['state']['diary']=m.read(m.old.snapshot(144))['state']['diary']
        self.assertEqual(student.propose(m.migrated(ablate),panel)['tool'],'skip')
        self.assertEqual(student.propose(m.migrated(s),panel)['tool'],'A0')

    def test_score(self):
        a,b=[self.g['blocks'][i] for i in [1,3]]
        self.assertEqual([x['stats']['actual']['both'] for x in (a,b)],[12,12])
        self.assertEqual([x['stats']['actual']['perfect'] for x in (a,b)],[31,30])
        self.assertEqual([k for k,v in self.g['criteria'].items() if not v],['prediction'])
        self.assertFalse(self.g['passed'])
        self.assertEqual(self.g['combined']['relevant'],48)
        self.assertEqual(self.g['combined']['stats']['actual']['net'],548.2)

    def test_processed_twins(self):
        a,b=[self.rows[x-169] for x in (236,249)]
        self.assertEqual([a['locked'][m]['station'] for m in ['live','tape']],[2,0])
        self.assertEqual([b['locked'][m]['station'] for m in ['live','tape']],[1,1])
        self.assertEqual(b['actual']['hit'],5)
        self.assertEqual(a['paired']['1']['muted']['hit'],6)

    def test_replication(self):
        d=m.read(repeat66.STOP)
        self.assertEqual(d['parent'],m.sha(m.STOP))
        self.assertEqual([r['seed'] for r in d['runs']],repeat66.seeds())
        self.assertEqual(sum(r['passed'] for r in d['runs']),14)
        self.assertEqual(sum(r['stats']['stats']['actual']['both'] for r in d['runs']),813)
        self.assertEqual(repeat66.fork(d['runs'][0]['seed']),d['runs'][0])

    def test_pool(self):
        d=m.read(pool66.STOP)
        self.assertEqual(d['plan'],m.sha(pool66.PLAN))
        self.assertEqual(m.read(pool66.PLAN)['seeds'],[r['seed'] for r in d['additional']])
        self.assertFalse(set(repeat66.seeds()).intersection(r['seed'] for r in d['additional']))
        self.assertEqual(d['main'],pool66.evaluate(self.plan['seed']))
        self.assertEqual(len(pool66.MAPS),625)
        pairs=[p for r in d['additional'] for p in r['pairs']]
        self.assertEqual(len(pairs),1024)
        counts=pool66.summarize(pairs)
        self.assertEqual((counts['old'],counts['new']),(880,910))
        self.assertEqual(d['summary']['passed'],False)

    def test_continuation(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)
            self.assertTrue(view66.extend(1,base=out).is_file())
            self.assertTrue(view66.extend(2,base=out).is_file())
            first=m.read(out/'tick-00000361.json')
            self.assertEqual(first['parent'],self.play['head'])
            self.assertEqual(first['prior'],self.rows[-1]['state'])
            self.assertEqual(first['earned'],self.rows[-1]['actual']['archive'])
            (out/'tick-00000362.json').write_text('{}',encoding='utf-8')
            with self.assertRaises(ValueError):view66.extend(1,base=out)
            self.assertFalse((out/'tick-00000364.json').exists())
        self.assertEqual((m.ROOT/'NOUS-66.html').read_bytes(),view66.offline(m.ROOT))
