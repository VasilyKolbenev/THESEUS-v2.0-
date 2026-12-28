import unittest
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
from nous import cedar68 as r,measure68 as m,lens68 as lens,view68,sol68,terra68
from nous.life65 import read,sha,digest

class Cedar68(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r.programs()
        cls.play=read(r.OUT/'play.json')
        cls.stop=read(r.STOP)
        cls.tape=cls.play['tape']
        cls.lens=read(lens.OUT)
        cls.p=cls.stop['primary']

    def test_chain(self):
        self.assertEqual(self.stop['play'],sha(r.OUT/'play.json'))
        self.assertEqual(self.stop['repeats'],sha(r.OUT/'replicas.json'))
        self.assertEqual(self.lens['parent'],sha(r.STOP))
        self.assertEqual(self.lens['source'],sha(r.ROOT/'nous/lens68.py'))
        s,parent,_=m.initial()
        state=digest(s)
        for t in range(1,737):
            a=read(m.entry(t))
            row=read(m.frame(t))
            self.assertEqual(a,row['intent'])
            self.assertEqual((a['parent'],a['prior']),(parent,state))
            self.assertEqual(a['first'],473+8*(t-1))
            self.assertEqual(row['items'],self.play['items'][t-1])
            state=row['state']
            parent=sha(m.frame(t))
            if t%32==0:
                i=472+8*t
                f=m.snapshot(i)
                self.assertEqual(self.stop['snapshots'][str(i)],sha(f))
                self.assertEqual(digest(read(f)['state']),state)
        self.assertEqual(parent,self.stop['head'])
        s=read(m.snapshot(6360))['state']
        self.assertEqual((s['age'],s['queue']['tick'],s['settled']),(6360,6360,6359))
        self.assertEqual(s['lab'],r.origin()['state']['lab'])
        self.assertAlmostEqual(s['credits'],54300.64)
        self.assertEqual(len(s['monitor']['history']),160)

    def test_before_bench(self):
        events=[]
        def action(x,h,left,slots,t):
            events.append('choice')
            self.assertEqual(h,())
            return 1
        bench=r.world.bench
        def log(*a):
            events.append('bench')
            return bench(*a)
        s,head,receipt=m.initial()
        case=r.world.schedule(r.plan()['seed'])[0]
        with patch.object(r.world,'bench',log):
            r.batch(s,case,head,receipt,action,lambda t,v:events.append('sealed'))
        self.assertEqual(events[:3],['choice','sealed','bench'])

    def test_panel_blind_to_depth_and_packet(self):
        case=r.world.schedule(r.plan()['seed'])[0]
        before=[]
        for d in (2,3):
            s,head,receipt=m.initial()
            r.batch(s,dict(case,depth=d,seed=d),head,receipt,sol68.choose,lambda t,a:before.append(a))
        self.assertEqual(before[0],before[1])
        self.assertEqual(set(before[0]),{'t','parent','prior','x','left','slots','action','first'})

    def test_budget_and_models(self):
        for j in range(0,len(self.tape),32):
            for name in m.METHODS:
                self.assertLessEqual(sum(a['actions'][name] for a in self.tape[j:j+32]),8)
        for d,a in zip(self.lens['details'],self.tape,strict=True):
            for k in ('sol','terra'):
                self.assertEqual(int(d['maps'][k][lens.idx(a['x'])]),a['actions'][k])
                self.assertEqual(len(d['maps'][k]),16)
        with self.assertRaises(ValueError):r.decision(lambda *a:1,[[[0]*4,1,1,0,1]]*8,[0]*4,9)
        self.assertEqual(r.args([[[0]*4,1,1,0,1]]*32,[0]*4,33)[2],8)

    def test_counterfactual(self):
        row=read(m.frame(150))
        self.assertEqual(row['intent']['x'],[0,1,0,0])
        self.assertEqual([o['i'] for o in row['items'] if o['other']<8],[1667,1671])
        self.assertTrue(all(o['hit']==8 for o in row['items']))
        self.assertTrue(all(a['pay'][0]['errors']==0 for a in self.tape[133:149]))
        self.assertEqual(self.lens['details'][149]['toggle']['sol'],[0,1,0,0])
        for a in self.tape:
            self.assertEqual(a['pay'][1]['errors'],0)
            self.assertEqual(a['pay'][0]['errors'],2*(a['depth']==3))
            if a['strict']:
                self.assertTrue(all(not q['pay'][0]['errors'] for q in self.tape[a['t']-4:a['t']-1]))

    def test_assessment(self):
        self.assertEqual(self.p,m.report(self.tape))
        self.assertEqual((self.stop['replicas'],self.stop['robust']),(16,True))
        self.assertEqual(self.p['totals']['sol']['strict'],45)
        for g,n,got in [('signal',24,20),('blind',14,3),('move',19,15),('still',0,0)]:
            k=self.p['groups'][g]
            self.assertEqual((k['strict'],k['stats']['sol']['strict']),(n,got))
            self.assertEqual(k['uniform']['strict'],n/4)

    def test_continue(self):
        self.assertEqual(view68.offline(r.ROOT),(r.ROOT/'NOUS-68.html').read_bytes())
        with TemporaryDirectory() as t:
            path=Path(t)
            self.assertEqual(view68.extend(1,base=path).name,'view-6368.html')
            file=path/'batch-00000737.json'
            self.assertEqual(read(file)['intent']['parent'],self.stop['head'])
            self.assertEqual(view68.extend(1,base=path).name,'view-6376.html')
            file.write_text('{}')
            with self.assertRaises(ValueError):view68.extend(1,base=path)
            with self.assertRaises(ValueError):view68.extend(0,base=path)
