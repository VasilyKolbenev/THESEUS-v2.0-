import unittest
from nous import port40 as port, bench40 as bench, judge40 as judge
from nous.routes39 import make, inputs, inspect_case

class BenchChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=port.plan()
        cls.play=judge.archive()

    def test_paired_worlds(self):
        for seed in range(100):
            for far in [False,True]:
                w,t=(make(seed,k,far) for k in 'WT')
                self.assertEqual(inputs(w),inputs(t))
                self.assertEqual(inspect_case(w),inspect_case(t))
                self.assertEqual(w['truth'],-t['truth'])

    def test_sockets_have_no_future(self):
        c=make(1159,'W')
        args=(self.p['layouts']['3'],(-1,1,-1),-1)
        self.assertEqual(bench.station(c,*args),bench.station(dict(c,truth=-c['truth']),*args))
        without_y={k:v for k,v in c.items() if k!='truth'}
        self.assertEqual(bench.station(c,*args),bench.station(without_y,*args))

    def test_terminals(self):
        for pins,expr,rule in [('','1','g'),('PP','P','g'),('XY','X*P','g'),('RZ','R*y','g'),
                                ('RZ','R*Z','Z'),('RZ','R','truth'),('Q','abs(Q,Q)','g')]:
            with self.assertRaises(ValueError): bench.blueprint(pins,expr,rule)

    def test_balance(self):
        for c in self.play['cities'].values():
            for t in c['bench'].values():
                for p in bench.CONTACTS:
                    for m in t['measures'][p]:
                        self.assertEqual(m['hits'],512)
                for pin in bench.PAIRS:
                    self.assertEqual(t['measures'][pin][1]['hits'],512)
                self.assertEqual(sum(t['measures'][pair][0]['hits']>512 for pair in bench.PAIRS),1)

    def test_sign_cancellation(self):
        for layout in self.p['layouts'].values():
            recipe=bench.reference(layout)
            for c in bench.sample(5,layout):
                twin=dict(c,pins={k:-x for k,x in c['pins'].items()})
                self.assertEqual(bench.apply(recipe,c)['choice'],bench.apply(recipe,twin)['choice'])

    def test_no_counterfactual_before_menu(self):
        for n in port.IDS:
            k=port.key(self.p,n,'A')
            ev=port.replay(self.p,k)
            s=ev[0]['screen']
            self.assertIn('LIST',s)
            self.assertNotIn('FIT',s)
            self.assertNotIn('SCAN',s)
            with self.assertRaises(ValueError):port.record(self.p,self.p['rows'][k],[],'FIT','PX | P*X | g | ok')

    def test_correct_table_columns(self):
        lines=port.rows(self.p,'2',0)
        table=port.table(lines,'RZ').splitlines()
        keys=table[0].split('|')[0].split()[1:]
        for text,c in zip(table[1:],lines):
            self.assertEqual(dict(zip(keys,map(int,text.split('|')[0].split()[1:]))),c['public'])

    def test_no_free_contacts(self):
        n='1'
        r=self.p['rows'][port.key(self.p,n,'A')]
        ev=[port.record(self.p,r,[],'LIST','ok')]
        ev.append(port.record(self.p,r,ev,'SCAN','XR | ok'))
        self.assertEqual(ev[-1]['net'],-2)
        with self.assertRaises(ValueError):port.record(self.p,r,ev,'SCAN','R | twice')
        self.assertIn('факт | XR',port.screen(self.p,r,ev))
        self.assertNotIn('факт | P',port.screen(self.p,r,ev))

    def test_shown_outcomes(self):
        for r in self.p['rows'].values():
            if r['arm'] not in 'ABC':continue
            ev=port.replay(self.p,port.key(self.p,r['n'],r['arm']))
            for v in port.posts(ev):
                sample=port.rows(self.p,r['n'],v['idx'])
                self.assertEqual(v['hits'],bench.rate(v['tool'],sample)['hits'])
                self.assertEqual(v['net'],v['hits']*4-4*len(v['tool']['pins'])-v['fixed'])

    def test_blind_inputs(self):
        p={**self.p,'seeds':self.p['seeds'][:4]+[123456,123457]}
        for k in p['rows']:
            self.assertEqual(port.replay(p,k),port.replay(self.p,k))

    def test_primary_cost(self):
        for n,c in self.play['cities'].items():
            rec=c['record']
            self.assertEqual(rec['energy'],32+4*sum(l['hit'] for q in rec['quarters'] for l in q['lines'])-rec['net'])
            for test in ('main','far'):
                a=c['arms']['A']
                self.assertEqual(a[test]['prior']['hits'],512)
                self.assertEqual(a[test]['advance'],a[test]['net']-a['fixed']-2048)
                self.assertEqual(a[test]['unplugged']['hits'],512)

    def test_transfer(self):
        hand=port.gifts(self.p)
        for n,x in hand.items():
            for arm in 'DE':
                r=self.p['rows'][port.key(self.p,n,arm)]
                note,gift=port.packet(self.p,r)
                self.assertEqual(note,x['note'])
                self.assertEqual(gift,x['sent'] if arm=='D' else None)
                if gift is None:
                    with self.assertRaises(ValueError):port.record(self.p,r,[],'LOAD','Unavailable')
                else:
                    self.assertEqual(port.record(self.p,r,[],'LOAD','ok')['tool'],gift)
        self.assertEqual(self.play['cities']['4']['arms']['E']['tool'],port.base('4'))

    def test_ledger(self):
        for n in port.IDS:
            a=port.state(n)
            h=judge.successor(self.p,n)
            self.assertEqual(h,port.get(port.OUT/f'next/{n}.json'))
            self.assertEqual(h['day'],42135)
            self.assertEqual(a['method39'],h['method39'])
            self.assertEqual(h['parent'],port.sha(port.source(n)))
            self.assertEqual(h['session'],port.key(self.p,n,'A'))
            ct=a['city']
            self.assertEqual(h['city']['stock'][2],ct['stock'][2]+2*(ct['capacity'][2]-ct['use'][2])-2-h['bench40']['energy'])
            for q in h['bench40']['quarters']:
                for x in q['lines']:
                    self.assertEqual(set(x['readings']),set(q['method']['pins']))
                    self.assertFalse(set(x)&{'world','leader','pair','layout'})

    def test_control_accuracy(self):
        for e in self.play['logs'].values():
            if e['arm'] not in 'UL':continue
            initial=e['events'][0]['screen'].split('Завершённые линии.\n')[1].splitlines()[1:17]
            cases=port.rows(self.p,e['n'],0)
            hits=sum(('A' if bench.apply(port.base(e['n']),c)['choice']==1 else 'B')==s[-1] for c,s in zip(cases,initial))
            self.assertEqual(hits,8 if e['arm']=='U' else 16)

    def test_bundle(self):
        self.assertEqual(len(self.play['logs']),28)
        self.assertEqual(self.play['count'],83)
        self.assertEqual(port.get(port.OUT/'play.json'),self.play)
        self.assertEqual(judge.offline(self.play),(port.ROOT/'NOUS-40.html').read_text('utf8'))
