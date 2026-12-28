import unittest
from nous import office39 as lab, mirror39 as mirror, judge39 as judge
from nous.routes39 import run,trials,inputs,batch,inspect_case,totals,KINDS
from nous.method39 import decide,policy

class MethodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=lab.plan()
        cls.play=judge.archive()
        cls.cases=trials(cls.p['draws'][3])

    def test_allowed_expressions(self):
        c=self.cases[0]
        r=run(policy('1 if abs(h)<=4 and not a>12 else 0','f*r+v-t'),c)
        self.assertTrue(r['paid'])
        self.assertEqual(r['choice'],1 if c['link']*r['info']['r']+r['info']['v']>r['info']['t'] else -1)

    def test_reject_outside_grammar(self):
        for s in ['abs(a,b)','a**2','(a,0)','s[0]','x','0.9','a / 0','a.w','sel(a)','True',
                  '1 # note','101','s '*150,'[i for i in a]','a if m else truth','a; b']:
            with self.subTest(s=s),self.assertRaises(ValueError):
                policy('0',s)

    def test_inspection_is_private(self):
        for name in 'ofrtv':
            with self.assertRaises(ValueError): policy(name,'a')
        data=inputs(self.cases[0])
        v=decide(policy('0','r-a+t-h+v-s+o+f-1'),data,lambda:self.fail('Unexpected inspection'))
        self.assertEqual(v,dict(paid=False,info=None,choice=-1))

    def test_branch_payments(self):
        for c in self.cases:
            a=run(policy('1','a'),c)
            b=run(policy('0','a'),c)
            self.assertEqual((a['choice'],a['net']+1),(b['choice'],b['net']))
            self.assertEqual(a['net'],4*a['hit']-1)

    def test_balanced_pairs(self):
        for j in (3,4):
            rows=trials(self.p['draws'][j],j==4)
            self.assertEqual(len(rows),720)
            for i in range(0,720,6):
                w,t,x,m,k,c=rows[i:i+6]
                self.assertEqual(''.join(v['kind'] for v in rows[i:i+6]),KINDS)
                self.assertEqual(w['truth'],-t['truth'])
                self.assertEqual(inputs(w),inputs(t))
                self.assertEqual(inspect_case(w),inspect_case(t))
                self.assertEqual(inputs(x),inputs(w))
                self.assertEqual(inputs(m),inputs(w))
                self.assertEqual(x['link'],-1)
                self.assertNotEqual(m['archive'],m['actual'])

    def test_holdout_absent_from_feedback(self):
        from copy import deepcopy
        p=deepcopy(self.p)
        p['draws'][3:]=[0,1]
        for k,r in p['slots'].items():
            self.assertEqual(lab.replay(p,k),lab.replay(self.p,k))

    def test_try_excludes_missing_information(self):
        v=lab.replay(self.p,lab.slot(self.p,'3','A'))
        self.assertEqual(v[2]['op'],'TRY')
        probe=lab.probe(self.p,v[:2],policy('1','v'))
        self.assertEqual(probe.count('n=0 '),4)
        self.assertIn('hits=9',v[3]['screen'])
        self.assertIn('hits=7',v[3]['screen'])

    def test_delay_matches_first(self):
        for n in lab.IDS:
            a,b=(lab.replay(self.p,lab.slot(self.p,n,r)) for r in 'AB')
            self.assertIn(a[0]['method']['score'],b[0]['screen'])
            self.assertIn(lab.block(self.p,0,a[0]['method'],False),b[0]['screen'])
            self.assertNotIn(' факт ',b[0]['screen'])
            self.assertNotIn('TRY',b[0]['screen'])
            self.assertIn(' факт ',a[1]['screen'])

    def test_ledger_timeline(self):
        self.assertEqual(len(self.play['logs']),16)
        self.assertEqual(sum(len(x['steps']) for x in self.play['logs'].values()),37)
        for k,r in self.p['slots'].items():
            ev=lab.replay(self.p,k)
            self.assertEqual(lab.screen(self.p,r,ev),'DONE')
            with self.assertRaises(ValueError):lab.record(self.p,r,ev,'KEEP','Record')

    def test_score_decomposition(self):
        for row in self.play['cities'].values():
            for test in ('main','far'):
                z=row['results'][test]
                for k,v in z.items():
                    self.assertEqual(v['net'],sum(i['net'] for i in v['by'].values()))
                    self.assertEqual(v['by']['W']['hits']+v['by']['T']['hits'],120)
                d=z['end']['diff']
                self.assertEqual(z['end']['delta'],4*(d['won']-d['lost'])-z['end']['cost']+z['start']['cost'])

    def test_mirror_observation_only(self):
        a,b=mirror.screen('N'),mirror.screen('S')
        lines=b.splitlines()
        self.assertIn('hits=8 cost=0 net=32',lines[-2])
        self.assertEqual(a.splitlines(),lines[:-2]+lines[-1:])
        self.assertEqual(sum(v['tag']=='S' for v in self.play['extra']['events'].values()),4)

    def test_shadow(self):
        v=self.play['cities']['4']['rows']
        self.assertEqual(totals([x['live'] for x in v])['net'],20)
        self.assertEqual(totals([x['off'] for x in v])['net'],32)
        self.assertTrue(all(x['off']['info'] is None for x in v))

    def test_biography(self):
        for n in lab.IDS:
            h=judge.successor(self.p,n)
            self.assertEqual(h,lab.get(lab.OUT/f'next/{n}.json'))
            prior=lab.state(n)
            self.assertEqual(h['day'],41952)
            self.assertEqual(h['trust38'],prior['trust38'])
            self.assertEqual(h['parent'],lab.sha(lab.prior(n)))
            q=h['method39']['quarters']
            for row in q:
                for v in row['lines']:
                    self.assertNotIn('kind',v)
                    self.assertNotIn('actual',v)
                    self.assertEqual(v['paid'],v['info'] is not None)
            ct=prior['city']
            self.assertEqual(h['city']['stock'][2],ct['stock'][2]+3*(ct['capacity'][2]-ct['use'][2])-sum(v['energy'] for v in q))
            self.assertEqual(h['method39']['active'],q[-1]['method'])

    def test_packaged(self):
        self.assertEqual(self.play,lab.get(lab.OUT/'play.json'))
        self.assertEqual(judge.offline(self.play),(lab.ROOT/'NOUS-39.html').read_text('utf-8'))
