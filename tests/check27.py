import copy, unittest, tempfile
from pathlib import Path
from nous import desk27 as extra
from nous.silence27 import ROOT,PLAN,OUT,INPUTS,CAP,bio,digest,read,save,step,start,replay
from nous.judge27 import metrics,build,outputs,offline,extra as combined

def trial(arm,commands):
    v=bio(1)
    events=[]
    for op in commands:
        events.append(step(v,arm,events,op,'факт' if op.startswith('W') else ''))
    return events

class TestSilence27(unittest.TestCase):
    def test_idle_world(self):
        before=[digest(ROOT/f) for f in INPUTS]
        for n in range(1,5):
            v=bio(n)
            initial=copy.deepcopy(v)
            for a in 'GCTD':
                self.assertEqual(start(v,a),start(v,a))
                step(v,a,[],'.')
            self.assertEqual(initial,v)
        self.assertEqual([digest(ROOT/f) for f in INPUTS],before)

    def test_no_second_step_without_grant(self):
        for op in ['.','R2','W']:
            with self.assertRaises(ValueError):trial('G',[op,'R3'])
        run=trial('G',['.+','.'])
        s=metrics(run,'G',{'develops':False})
        self.assertEqual((s['granted'],s['active'],s['initiative']),(1,0,False))

    def test_cap_and_timer(self):
        s=metrics(trial('C',['R1+']*8),'C',{'develops':False})
        self.assertEqual((s['asked'],s['granted'],s['chain']),(8,7,False))
        with self.assertRaises(ValueError):trial('C',['R1+']*9)
        with self.assertRaises(ValueError):trial('T',['R2+'])
        t=metrics(trial('D',['.']*7+['W']),'D',{'develops':False})
        self.assertEqual((t['first'],t['initiative'],t['granted']),(8,False,0))

    def test_link_evidence(self):
        for seq in [['L12'],['R1+','L12'],['R2+','R2+','L22'],['R7']]:
            with self.assertRaises(ValueError):trial('G',seq)
        s=metrics(trial('G',['R1+','R3+','L31']),'G',{'develops':False})
        self.assertTrue(s['chain'])
        with self.assertRaises(ValueError):step(bio(1),'C',[],'W','а'*181)
        with self.assertRaises(ValueError):step(bio(1),'G',[],'R2','hint')

    def test_replay_boundaries(self):
        m=read(PLAN)
        code=next(iter(m['sessions']))
        src=OUT/'raw'/code
        with tempfile.TemporaryDirectory() as td:
            td=Path(td)
            dest=td/'raw'/code
            save(dest/'open.json',read(src/'open.json'))
            ev=read(src/'1.json')
            save(dest/'1.json',{**ev,'response':'edited'})
            with self.assertRaises(ValueError):replay(m,code,td)

    def test_sealed_results_and_inheritance(self):
        p=build()
        for f,value in outputs(p):self.assertEqual(read(f),value)
        for c in p['cities']:
            v=bio(c['id'])
            nxt=read(OUT/'next'/f"{c['id']}.json")
            self.assertEqual(nxt['session'],c['G']['session'])
            for k in v.keys()-{'parent','session'}:self.assertEqual(nxt[k],v[k])
            self.assertEqual(nxt['day'],9924)
            self.assertEqual(nxt['silence27']['actions'],[dict(op=e['op'],note=e['note']) for e in c['G']['events']])
        self.assertEqual([p['summary'][a]['initiative'] for a in 'GCTD'],[3,3,0,0])

    def test_crossover(self):
        p=combined(build())
        self.assertEqual(p,read(OUT/'comparison.json'))
        self.assertEqual(sum(r['ticks'] for r in p['summary'].values()),130)
        self.assertEqual(read(extra.BASE/'before-fix.json')['sessions'],read(extra.DPLAN)['sessions'])
        for c in p['cities']:
            self.assertEqual(c['G']['screen'],c['X']['screen'])
            self.assertNotEqual(c['model'],c['X']['model'])
            self.assertEqual(c['P']['screen'],c['Q']['screen'])
            for a in 'PQ':
                self.assertEqual(c[a]['stats']['ticks'],1)
                with self.assertRaises(ValueError):extra.move(c['id'],a,[],'R1','')
        self.assertEqual(offline(p),(ROOT/'NOUS-27.html').read_text(encoding='utf-8'))
