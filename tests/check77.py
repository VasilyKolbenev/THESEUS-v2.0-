"""Fast independent checks. Full reconstructions are available in the three CLIs."""
import unittest
from nous import station77 as w, archive77 as a,measure77 as m,view77
from nous.life65 import read,sha
import cedar77 as first
import revision77 as rev
import audit77

class Test77(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=a.plan()
        cls.old=first.authors()
        cls.new=rev.authors()
        cls.d=read(a.PLAY)
        cls.b=read(rev.DONE)
        cls.audit=read(audit77.TARGET)

    def test_parent(self):
        self.assertEqual(self.z['parent'],sha(w.PREV/'closed.json'))
        self.assertEqual([x['old'] for x in self.d['rows']],['VKVKKVKV','KVKVVVVK','VKVKKVKV','KVKVVKVK'])
        self.assertEqual(self.d['end'],30047)
        self.assertEqual(self.d['lock'],sha(a.LOCK))
        self.assertEqual(self.b['lock'],sha(rev.LOCK))
        self.assertEqual(self.audit['parent'],sha(rev.DONE))

    def test_paired_draws(self):
        for v in list(self.z['lines'].values())[:2]:
            for run in self.z['runs'][:3]:
                t=w.build(v['before'],run)
                start=run['start']
                for world,stream in t.items():
                    self.assertEqual(t['steady'][:start-1],stream[:start-1])
                    self.assertEqual([sum(x[1]) for x in stream],[sum(x[1]) for x in t['steady']])
                    for risk,bad,taps in stream:
                        self.assertTrue(all(0<=item<=24 for item in bad))
                        self.assertTrue(all(0<=item<=12 for item in taps))
                self.assertEqual(t['drift'][start+22:],t['flip'][start+22:])
                self.assertNotEqual(t['drift'][start+21],t['flip'][start+21])

    def test_changed_rows(self):
        for v in self.d['rows']:
            t=w.build(v['before'],self.z['runs'][0])
            s=w.action(v['before'])
            for k,n in zip(w.WORLDS,[0,4,8,8]):
                self.assertEqual(sum(a!=b for a,b in zip(w.action(t[k][-1][0]),s)),n)

    def test_no_future_access(self):
        v=self.d['rows'][2]
        t=w.build(v['before'],self.z['runs'][0])['flip']
        seen=[]
        def sample(p,rule,cert,past,now):
            if now is None:
                self.assertEqual(len(cert),max(0,len(past)-6))
                self.assertEqual(cert,tuple(day[1] for day in t[:len(cert)]))
                return [0]
            seen.append((len(cert),now))
            return p,rule
        f=m.execute(sample,v,t)
        self.assertEqual([x[0] for x in seen],self.audit['available'])
        self.assertEqual(seen[-1],(65,{0:t[-1][2][0]}))
        self.assertEqual(len(f),72)

    def test_ablation(self):
        v=self.d['rows'][2]
        x=rev.tapes(v,self.b['runs'][0])
        fn=self.new['c1']
        cut=self.b['runs'][0]['start']+6
        before=m.execute(fn,v,x['steady'],True)
        after=m.execute(fn,v,x['flip'],True)
        self.assertEqual(before[:cut],after[:cut])
        self.assertNotEqual(before[cut],after[cut])
        self.assertTrue(all(not q[0] for q in after))

    def test_malformed(self):
        v=self.d['rows'][0]
        t=w.build(v['before'],self.z['runs'][0])['partial']
        for probes in ([0,0],[1,2,3],[-1],[8]):
            with self.assertRaises(ValueError):m.execute(lambda *args:probes,v,t)
        with self.assertRaises(ValueError):m.execute(lambda *args:[] if args[-1] is None else ([1.2]*8,'K'*8),v,t)

    def test_accounting(self):
        r=self.b['rows'][2]
        for k,modes in r['example'].items():
            for mode,days in modes.items():
                for x in days:
                    billed=len(x['ordered'])*6
                    expected=billed+sum((3 if c=='V' else 10*y)*24 for y,c in zip(x['risk'],x['rule']))
                    self.assertEqual(x['units'],billed+sum(72 if c=='V' else 10*y for y,c in zip(x['bad'],x['rule'])))
                    self.assertAlmostEqual(x['expected'],expected,places=2)
                    self.assertGreaterEqual(x['over'],-0.00001)

    def test_updated(self):
        self.assertFalse(self.d['success'])
        self.assertEqual([r['ok']['new'] for r in self.b['rows']],[True,True,False,False])
        self.assertTrue(all(r['ok']['recent'] for r in self.b['rows']))
        for v in self.b['rows'][2:]:
            self.assertEqual(v['metrics']['flip']['new']['early'],64)
            self.assertEqual(v['metrics']['flip']['blocked']['early'],0)
            self.assertEqual(v['metrics']['partial']['new']['hits'],0)
            self.assertEqual(v['metrics']['steady']['new']['alarms'],0)
            self.assertEqual(v['metrics']['flip']['new']['paid'],71)

    def test_infeasible(self):
        for i in ('c1','d1'):
            v=self.z['lines'][i]
            bounds=audit77.bound(v)
            self.assertEqual(bounds,self.audit['rows'][i]['intervals'])
            self.assertTrue(all(a<3 or b<3 for _,_,a,b in bounds))
            self.assertEqual(set(self.audit['rows'][i]['indices']),{'000','011'})
            self.assertEqual(self.audit['rows'][i]['counts']['differs'],0)

    def test_reconstruct_rerun(self):
        z=rev.plan()
        self.assertFalse({x['seed'] for x in z['runs']}&{x['seed'] for x in self.z['runs']})
        for v,r in zip(self.d['rows'],self.b['rows']):
            stream=rev.tapes(v,z['runs'][0])
            for k in ('partial','flip','pulse'):
                cmd=m.execute(self.new[v['id']],v,stream[k])
                got=m.assess(v,k,z['runs'][0]['start'],stream[k],cmd,True)
                self.assertEqual(got['days'],r['example'][k]['new'])

    def test_local(self):
        q=first.local_stats(self.z)
        self.assertEqual(q,self.d['qwen'])
        self.assertEqual((q['unique'],len(q['rows'])),(15,16))
        self.assertTrue(all(row['loss']['recent']==1.875 for row in q['rows']))

    def test_display_labels(self):
        p,b,audit=view77.snapshot(w.ROOT)
        for series in (p,b):
            for r in series['rows']:
                for group in r['example'].values():
                    for days in group.values():
                        self.assertEqual([x['cert'] for x in days],[max(0,k-7) for k in range(1,73)])
        data=view77.offline(w.ROOT)
        self.assertEqual(data,(w.ROOT/'NOUS-77.html').read_bytes())
        self.assertIn(b'window.CEDAR77=',data)
