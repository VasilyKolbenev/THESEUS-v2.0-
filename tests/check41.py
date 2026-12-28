import unittest
from nous import channel41 as sim, desk41 as desk, judge41 as judge,readout41 as extra

class CheckPerception(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=desk.plan()
        cls.play=judge.archive()

    def test_matched_histories(self):
        for n in desk.IDS:
            seed=self.p['seeds'][n]
            t=desk.kit(n)
            self.assertEqual(sim.observe(seed,'F',t),sim.observe(seed,'W',t))
            for arm in 'AV':
                a,b=(desk.screen(self.p,self.p['rows'][desk.key(self.p,n,arm,m)],[]) for m in 'FW')
                self.assertEqual(a,b)

    def test_exogenous_outcomes(self):
        for n in desk.IDS:
            for m in sim.MODES:
                a,b=(sim.perform(self.p['seeds'][n],m,desk.kit(n),dict(first=s,spare=s,swap=ch))
                     for s,ch in [('g',False),('-g',True)])
                self.assertEqual([x['y'] for x in a],[x['y'] for x in b])
                self.assertEqual([x['g'] for x in a[64:]],[x['g'] for x in b[64:]])

    def test_new_unit_separates(self):
        for n in desk.IDS:
            v=[sim.perform(self.p['seeds'][n],m,desk.kit(n),dict(first='-g',spare='g',swap=False)) for m in 'FW']
            self.assertEqual(v[0][:64],v[1][:64])
            for a,b in zip(v[0][64:],v[1][64:]):
                self.assertEqual(a['g'],-b['g'])
                self.assertEqual(a['hit']+b['hit'],1)

    def test_probe_truth(self):
        for n in desk.IDS:
            for mode in 'FSW':
                t=sim.trace(100,mode,desk.kit(n),sim.design('++--','p*x*k'),0)
                self.assertEqual([x['value'] for x in t],[-1 if mode=='F' else 1]*4)
            self.assertTrue(all(x['x']==1 for x in sim.trace(100,'D',desk.kit(n),sim.design('+-'*8,'x'),1)))

    def test_noise_grows(self):
        for n in desk.IDS:
            a,b=(sim.observe(self.p['seeds'][n],m,desk.kit(n)) for m in 'SN')
            self.assertEqual(a[:12],b[:12])
            self.assertEqual([sum(s['x']!=t['x'] for s,t in zip(u,v)) for u,v in zip(a[12:],b[12:])],[1,2,3,3])

    def test_bounds(self):
        for seq,formula in [('+','y'),('-','mode'),('','k'),('+'*17,'k'),('+++1','g'),('+-','g/0')]:
            with self.assertRaises(ValueError):sim.design(seq,formula)
        self.assertEqual(sim.classify('-x*p'),'-g')
        self.assertEqual(sim.classify('x*p'),'g')
        self.assertEqual(sim.classify('x'),'other')

    def test_no_tests_without_menu(self):
        r=self.p['rows'][desk.key(self.p,'1','A','F')]
        with self.assertRaises(ValueError):desk.record(self.p,r,[],'PATCH','+- | k*g | test')
        u=dict(r,arm='U')
        with self.assertRaises(ValueError):desk.record(self.p,u,[desk.record(self.p,u,[],'LIST','ok')],'PATCH','+- | k*g | test')
        v=dict(r,arm='V')
        event=desk.record(self.p,v,[],'PATCH','++--+ | k*g | test')
        self.assertEqual(event['fee'],2)
        with self.assertRaises(ValueError):desk.record(self.p,v,[event,event],'PATCH','+- | k*g | test')

    def test_formula_no_target(self):
        r=self.p['rows'][desk.key(self.p,'1','A','F')]
        for v in ['k','y','value','mode','result']:
            with self.assertRaises(ValueError):desk.record(self.p,r,[],'RUN',v+' | g | ok')

    def test_branch_cost_and_repeat(self):
        for n,c in self.play['cities'].items():
            for a,r in c['stats'].items():
                ev=self.play['logs'][r['k']]['events']
                self.assertEqual(r['fee'],sum(x['fee'] for x in ev))
                lines=sim.perform(self.p['seeds'][n],a[1],desk.kit(n),r['order'])
                self.assertEqual(r['net'],4*sum(x['hit'] for x in lines)-r['fee'])

    def test_identical_control(self):
        for n,c in self.play['cities'].items():
            a,b=(c['stats'][z] for z in ('UF','UW'))
            self.assertEqual(a['k'],b['k'])
            self.assertFalse(a['correct'] and b['correct'])

    def test_four_changed_symbols(self):
        for n,c in self.play['cities'].items():
            a,b=(self.play['logs'][c['stats'][z]['k']]['events'][0]['screen'] for z in ('BF','BW'))
            self.assertEqual(len(a),len(b))
            self.assertEqual([(x,y) for x,y in zip(a,b) if x!=y],[('-','+')]*4)

    def test_only_main_continues(self):
        for n,c in self.play['cities'].items():
            prior=desk.state(n)
            h=judge.successor(self.p,n,c['stats'])
            self.assertEqual(h,desk.get(desk.OUT/f'next/{n}.json'))
            self.assertEqual(prior['bench40'],h['bench40'])
            self.assertEqual(h['day'],45055)
            self.assertEqual(h['session'],c['stats']['A'+c['actual']]['k'])
            self.assertEqual(h['parent'],desk.sha(desk.prior(n)))
            t=h['sense41']
            self.assertEqual(len(t['receipts']),128)
            self.assertFalse(set(t)&{'mode','label','correct','seed'})
            ct=prior['city']
            self.assertEqual(h['city']['stock'][2],ct['stock'][2]+32*(ct['capacity'][2]-ct['use'][2])-16-t['energy'])

    def test_text_action_gap(self):
        z=[v for c in self.play['cities'].values() for k,v in c['stats'].items() if k.startswith('B')]
        self.assertEqual(sum(row['diagnosed'] for row in z),8)
        self.assertEqual(sum(row['correct'] for row in z),5)
        self.assertEqual(sum(self.play['cities']['1']['stats']['BW']['hits']),6)

    def test_package(self):
        self.assertEqual(len(self.play['logs']),40)
        self.assertEqual(self.play['commands'],107)
        self.assertEqual(extra.tool(self.p),{'pattern':'++--','meter':'p*x*k'})
        self.assertEqual(self.play,desk.get(desk.OUT/'play.json'))
        self.assertEqual(judge.offline(self.play),(desk.ROOT/'NOUS-41.html').read_text('utf8'))
