import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from nous import vault69 as v,season69 as env,review69,future69 as future,reflect69,sol68,view69
from nous.life65 import read,sha,check,digest

class Cedar69(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=review69.plan()
        cls.lock=read(v.LOCK)
        cls.play=read(v.OUT/'play.json')
        cls.stop=read(v.STOP)
        cls.tape=cls.play['tape']
        cls.p=cls.stop['primary']
        cls.audit=read(v.OUT/'audit.json')

    def test_inheritance(self):
        s,parent,receipt=future.initial(self.lock)
        self.assertEqual(self.stop['play'],sha(v.OUT/'play.json'))
        self.assertEqual(self.stop['repeats'],sha(v.OUT/'replicas.json'))
        self.assertEqual(parent,sha(v.old.frame(736)))
        self.assertEqual(s['age'],6360)
        self.assertEqual(s['monitor'],v.origin()['state']['monitor'])
        state=digest(s)
        for t,case in enumerate(env.schedule(self.plan['seed']),737):
            a=read(v.intent(t))
            row=read(v.frame(t))
            self.assertEqual((row['case'],row['intent']),(case,a))
            self.assertEqual(a['first'],6361+(t-737)*8)
            self.assertEqual((a['parent'],a['prior']),(parent,state))
            self.assertEqual(row['items'],self.tape[t-737]['items'])
            state=row['state']
            parent=sha(v.frame(t))
            if t%32==0:
                i=472+8*t
                f=v.snapshot(i)
                self.assertEqual(sha(f),self.stop['snapshots'][str(i)])
                self.assertEqual(digest(read(f)['state']),state)
        self.assertEqual(parent,self.stop['head'])
        s=read(v.snapshot(10456))['state']
        self.assertEqual((s['age'],s['queue']['tick'],s['settled']),(10456,10456,10455))
        self.assertEqual(s['revision']['source'],sha(v.LOCK))
        self.assertAlmostEqual(s['credits'],89577.0,places=4)
        self.assertEqual(s['monitor']['t'],1248)

    def test_order_and_hidden(self):
        initial=v.origin()['state']['monitor']['history']
        a=read(v.OUT/'hypothesis.json')
        b=read(v.OUT/'rehearsal.json')
        self.assertEqual(a['observations'],digest(initial))
        self.assertEqual(a['proposal'],reflect69.propose(initial))
        self.assertEqual(a['plan'],sha(v.PLAN))
        self.assertEqual(b['proposal'],sha(v.OUT/'hypothesis.json'))
        self.assertEqual(self.lock['selection']['record'],sha(v.OUT/'rehearsal.json'))
        stamps=[q['at'] for q in [self.plan,a,b,self.lock,self.stop]]
        self.assertTrue(all(x<y for x,y in zip(stamps,stamps[1:])))
        base=env.schedule(self.plan['seed'])[0]
        events=[]
        bench=future.station
        def sensor(*args):
            events.append('open')
            return bench(*args)
        outcomes=[]
        for d in (2,3):
            s,head,receipt=future.initial(self.lock)
            def commit(t,entry):
                events.append('seal')
                outcomes.append(entry)
            with patch.object(future,'station',sensor):
                future.batch(s,dict(base,depth=d,seed=d),head,receipt,sol68.choose,commit)
        self.assertEqual(outcomes[0],outcomes[1])
        self.assertEqual(events[0],'seal')
        self.assertEqual(set(outcomes[0]),{'t','parent','prior','x','left','slots','action','first'})

    def test_veto(self):
        s=self.lock['selection']
        self.assertFalse(s['adopted'])
        self.assertEqual(s['probe']['changes'],220)
        self.assertEqual(s['probe']['delta']['total'],-190.24)
        self.assertEqual(s['proposal']['edit']['key'],'check_64')
        self.assertEqual(s['proposal']['edit']['level'],12)
        self.assertEqual(s['proposal']['count'],420)
        self.assertIsNone(reflect69.propose([])['edit'])
        self.assertFalse(reflect69.accept(s['probe']['result'],s['prior']))
        self.assertTrue(reflect69.accept(s['prior'],s['probe']['result']))
        self.assertFalse(reflect69.accept(s['prior'],s['prior']))

    def test_bank(self):
        self.assertEqual(v.book(769,5),13)
        self.assertEqual(v.book(769,5,False),8)
        self.assertEqual(v.book(770,5),5)
        for k in self.tape[0]['arms']:
            balance=0
            for row in self.tape:
                left=v.book(row['t'],balance,k!='expire')
                outcome=row['arms'][k]
                self.assertEqual(outcome['left'],left)
                self.assertEqual(outcome['end'],left-outcome['buy'])
                balance=outcome['end']
                self.assertGreaterEqual(balance,0)
        with self.assertRaises(ValueError):v.choose(lambda *a:1,[],[0]*4,1,0)

    def test_matched_inputs(self):
        for row in self.tape:
            self.assertEqual(row['arms']['main'],row['arms']['prior'])
            actual=row['arms']['main']['buy']
            for k,score in row['arms'].items():
                key='hit' if actual==score['buy'] else 'other'
                self.assertEqual(sum(m[key]<8 for m in row['items']),score['errors'])
        self.assertEqual(self.p['start'],193)
        self.assertEqual(self.tape[192]['t'],929)
        self.assertEqual(self.tape[202]['t'],939)
        self.assertEqual(self.tape[202]['arms']['edit']['errors'],2)
        self.assertEqual(self.tape[202]['arms']['main']['errors'],0)
        self.assertEqual(self.p['policies']['main']['danger']['useful'],34)
        self.assertEqual(self.p['policies']['edit']['danger']['useful'],11)
        self.assertFalse(self.stop['robust'])

    def test_audit(self):
        z=self.audit
        self.assertEqual(z['parent'],sha(v.STOP))
        self.assertEqual(z['source'],sha(v.ROOT/'nous/audit69.py'))
        self.assertEqual(z['single']['delta'],10.04)
        self.assertEqual(z['coupled']['delta'],-13.08)
        self.assertEqual(z['advantages']['priorwins'],16)
        self.assertAlmostEqual(sum(z['future_delta']),-92.92)
        self.assertEqual([x['seed'] for x in z['replicas']],self.plan['replicas'])

    def test_extension(self):
        self.assertEqual(view69.offline(v.ROOT),(v.ROOT/'NOUS-69.html').read_bytes())
        with TemporaryDirectory() as root:
            path=Path(root)
            self.assertEqual(view69.extend(1,base=path).name,'view-10464.html')
            file=path/'batch-00001249.json'
            self.assertEqual(read(file)['intent']['parent'],self.stop['head'])
            file.write_text('{}')
            with self.assertRaises(ValueError):view69.extend(1,base=path)
            with self.assertRaises(ValueError):view69.extend(0,base=path)
