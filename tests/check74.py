import unittest
from itertools import product
from tempfile import TemporaryDirectory
from pathlib import Path
from nous import station74 as w, archive74 as a,measure74 as m,view74
from nous.life65 import read,sha
import contrast74 as extra

class Cedar74(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=a.plan()
        cls.g=a.grid()
        cls.play=m.close()
        cls.main={v['id']:v for v in cls.play['rows'] if v['reader']!='local'}
        cls.ctrl=extra.summary()['rows']

    def test_biographies(self):
        self.assertEqual(len(self.main),8)
        self.assertEqual(sha(w.PREV/'closed.json'),w.LOCK)
        for k,p in self.z['pairs'].items():
            self.assertEqual(p['age'],15096)
            self.assertNotEqual(p['writer'],p['reader'])
            self.assertEqual(p['head'],sha(w.PREV/p['from73']/'only-end.json'))
            self.assertEqual(sorted(''.join(p['open'])),list(w.ARRAYS))
            self.assertEqual(w.dawn(p,0),w.dawn(self.z['pairs'][dict(a='c',b='d',c='a',d='b')[k]],0))
    def test_empty_bounds(self):
        for k,p in self.z['pairs'].items():
            p0=self.g['links'][k+'0']['empty']
            p1=self.g['links'][k+'1']['empty']
            self.assertEqual(p0,p1)
            raw=self.g['jobs'][p0]['prompt']
            self.assertIn('(empty)',raw)
            self.assertNotIn('Available arrays',raw)
            for x,y in product(p['open'][0],p['open'][1]):
                for a1,b1 in product('CG',repeat=2):
                    pair=[x+a1,y+b1]
                    for guess in [l+t for l in w.ARRAYS for t in w.KINDS]:
                        self.assertLessEqual(pair.count(guess),1)
    def test_no_hidden_fields(self):
        for j,r in self.g['jobs'].items():
            packet=r['packet']
            self.assertEqual(set(packet),{'previous','am','pm','strips'})
            self.assertEqual(w.dusk(packet),r['prompt'])
            p=self.z['pairs'][j[0]]
            for f in ('previous','am','pm'):self.assertEqual(packet[f],p[f])
            self.assertNotIn('Opened ',r['prompt'])
            self.assertNotIn('strip persist',r['prompt'])
    def test_capacity(self):
        p=self.z['pairs']['a']
        s=w.outcome(p,0,'JC','W '+'Z'*120)
        self.assertEqual(s,dict(text='Z'*72,field=None,spent=1))
        self.assertEqual(w.outcome(p,0,'JC','F')['field'],p['sky'])
        self.assertEqual(w.outcome(p,0,'JC','X')['text'],'')
        for task,op in [('MC','W J'),('JC','W '),('JC','W X\nX'),('X','W J')]:
            with self.assertRaises(ValueError):w.outcome(p,0,task,op)
    def test_raw(self):
        author=read(w.OUT/'raw-strip.json')['input']
        self.assertEqual(set(author),{'a0','a1','c1','d1'})
        for i,v in author.items():
            self.assertEqual(self.g['turns'][i]['text'],v[1:].lstrip())
            self.assertIn(self.main[i]['task'],v)
        responses=read(w.OUT/'raw-dusk.json')
        self.assertEqual(set(responses),set(self.g['jobs']))
        for j,msg in responses.items():
            self.assertEqual(msg.replace(' ',''),a.receive(self.g,j,self.g['jobs'][j]['reader'])['answer'])
    def test_forks(self):
        for i in ('a0','a1'):
            v=self.main[i]
            peer=self.main[v['peer']]
            self.assertEqual(v['arms']['foreign']['head'],peer['arms']['own']['head'])
            self.assertEqual(v['arms']['both']['answer'],v['truth'])
            self.assertEqual(self.g['jobs'][v['arms']['both']['job']]['packet']['strips'],[v['text'],peer['text']])
            self.assertEqual(v['arms']['foreign']['answer'],peer['truth'])
            self.assertFalse(v['arms']['foreign']['exact'])
    def test_data(self):
        v=self.main['d1']
        self.assertEqual(v['truth'],'KG2')
        self.assertEqual(v['arms']['false']['answer'],'KC4')
        for row in self.main.values():
            if row['task']=='X':
                self.assertEqual(row['arms'],{})
                self.assertIsNone(row['truth'])
                self.assertFalse((w.OUT/'morning'/(row['id']+'-panel.json')).exists())
                continue
            self.assertTrue(row['arms']['false']['wrong'])
            self.assertTrue(row['arms']['false']['calculated'])
            self.assertFalse(row['arms']['false']['exact'])
    def test_all_counts(self):
        for i,j in product(range(16),repeat=2):
            am={'J':format(i,'04b')}
            pm={'J':format(j,'04b')}
            self.assertEqual(w.report(am,pm,'JC'),'JC'+str((i^j).bit_count()))
            self.assertEqual(w.report(am,pm,'JG'),'JG'+str((j&~i).bit_count()))
    def test_summary(self):
        for tag,n,started,own,empty,passed in [('terra',4,2,2,1,1),('sol',4,2,2,0,0),('local',8,4,0,0,0)]:
            s=self.play['stats'][tag]
            self.assertEqual((s['n'],s['started'],s['wrote']),(n,started,started))
            self.assertEqual(s['strict'],passed)
            self.assertEqual((s['arms']['own']['exact'],s['arms']['empty']['exact']),(own,empty))
        self.assertEqual(self.play['unique'],14)
    def test_order(self):
        last=read(a.STOP)['at']
        for i,rec in self.main.items():
            v=a.begin(self.z,i,'start')
            self.assertNotIn('strip',v['prompt'])
            self.assertNotIn('new controller',v['prompt'])
            self.assertLess(v['at'],self.g['at'])
            if rec['truth']:
                self.assertLess(v['at'],a.begin(self.z,i,'panel')['at'])
                self.assertLess(a.begin(self.z,i,'panel')['at'],self.g['at'])
        for j,job in self.g['jobs'].items():
            for tag in ('local',job['reader']):
                rec=a.receive(self.g,j,tag)
                self.assertLess(self.g['at'],rec['at'])
                self.assertLess(rec['at'],last)
                self.assertEqual(rec['prompt'],job['prompt'])
        self.assertLess(last,read(extra.PLAN)['at'])
    def test_extra(self):
        q=extra.layout()
        self.assertEqual(len(q['probes']),12)
        for i,d in self.ctrl.items():
            def msg(k):return q['probes'][i+'-'+k]['prompt']
            self.assertEqual(msg('quiet'),msg('shown').replace(extra.NOTICE,''))
            self.assertTrue(d['exact'])
            self.assertNotIn(d['task'],d['answers']['quiet'])
            self.assertIn('['+d['task']+']',msg('short'))
            self.assertEqual(d['answers']['shown'][0],'W')
        self.assertEqual(sum(r['answers']['quiet'][0]=='W' for r in self.ctrl.values()),2)
    def test_integrity(self):
        with TemporaryDirectory() as d:
            f=Path(d)/'one.json'
            rec=a.stamp(f,dict(entry='L'),0,True)
            with self.assertRaises(ValueError):a.stamp(f,dict(entry='R'),0)
            with self.assertRaises(ValueError):a.stamp(f,dict(entry='L'),0,True)
            with self.assertRaises(ValueError):a.stamp(f,dict(entry='L'),rec['at'])
        self.assertEqual(sha(a.PLAY),read(a.STOP)['play'])
    def test_offline(self):
        self.assertEqual(view74.offline(w.ROOT),(w.ROOT/'NOUS-74.html').read_bytes())
