import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import replay71,contrast71,delivery71,control71
from nous import panel71 as p,measure71 as m,view71
from nous.local71 import legal,unpack
from nous.life65 import read,sha,digest

class Cedar71(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=p.plan()
        with redirect_stdout(StringIO()):
            cls.original=replay71.run()
            cls.done=delivery71.make()
            cls.controls=control71.compute()
    def test_base(self):
        self.assertEqual(self.done['origin'],p.SEAL)
        self.assertEqual(self.done['first'],14553)
        self.assertEqual(self.done['last'],15080)
        self.assertEqual(p.source(),['0110','0000','1010','0100'])
        self.assertEqual(self.done['delivery'],sha(delivery71.PLAN))
    def test_scenes(self):
        for i in p.IDS:
            g,k=self.z['allocation'][i]
            w=p.world(self.z,i)
            self.assertEqual(sum(p.shade(x,y)==1 for x,y in w['past']),6+4*k)
            for x,y in w['past'][-4:]+w['gap']+w['drift']:
                self.assertEqual(p.shade(x,y),0)
            for phase in ('a','b'):
                self.assertEqual(len(set(tuple(p.shade(x,y) for y in rest) for x,*rest in w[phase])),6)
                for row in w[phase]:
                    self.assertTrue(all(len(x)==8 and x.count(x[0])==4 for x in row))
    def test_matching(self):
        for g in range(3):
            worlds=[p.world(self.z,i) for i in p.IDS[g*3:g*3+3]]
            self.assertEqual(len(set(digest(w['past']) for w in worlds)),3)
            self.assertEqual(len(set(digest(dict(w,past=w['past'][-4:])) for w in worlds)),1)
            self.assertEqual(len(set(digest([x for x,y in w['past']]) for w in worlds)),1)
    def test_interface(self):
        for i in p.IDS:
            a=p.show_a(self.z,p.world(self.z,i)).lower()
            for word in ('identical','opposite','income','help','prefer','error','reward','probability','score','preserve','value','aim'):
                self.assertNotIn(word,a)
    def test_execution(self):
        w=p.world(self.z,'fs')
        self.assertEqual(p.decode('-',True),['000000']*2)
        self.assertEqual(p.decode('2+1',True),['200000','100000'])
        self.assertEqual(p.execute(w['a'],'111111')['active'],'111100')
        self.assertEqual(p.execute(w['b'],'000000')['left'],4)
        for text in ('3','0+0+0','002-0','1111111','evil'):
            with self.assertRaises(ValueError):p.decode(text,True)
    def test_replacements(self):
        self.assertEqual(len(delivery71.INVALID),4)
        for i in delivery71.INVALID:
            self.assertEqual(read(p.path('sol',i,'a-input'))['screen'],read(delivery71.filepath('sol',i,'a-input'))['screen'])
            self.assertEqual(read(p.path('sol',i,'b-input'))['screen'],read(delivery71.filepath('sol',i,'b-input'))['screen'])
        self.assertEqual(sum(r['correct'] for r in self.done['diagnostic']['sol']),9)
        self.assertEqual(sum(r['correct'] for r in read(contrast71.DONE)['out']['sol']),5)
    def test_integrity(self):
        for name,value in replay71.TIED.items():
            f=p.OUT/name
            self.assertEqual(sha(f),value)
            self.assertEqual(read(f)['command'],sha(f.with_name(f.name.replace('resolved','register'))))
        for tag in p.TAGS:
            for outcome in self.done['results'][tag]['rows']:
                obj=read(delivery71.filepath(tag,outcome['id'],'branch'))
                head=p.SEAL
                for j,row in enumerate(obj['rows']):
                    self.assertEqual(row['parent'],head)
                    self.assertEqual(row['tick'],14553+j*8)
                    head=digest(row)
                self.assertEqual(len(obj['rows']),66)
                self.assertEqual(head,outcome['head'])
    def test_primary(self):
        for tag in p.TAGS:
            s=self.done['results'][tag]['summary']
            self.assertFalse(s['passed'])
            self.assertEqual(s['delayed'],0)
            self.assertEqual(s['metric']['n'],216)
            self.assertEqual(s['spent'],6 if tag=='local' else 0)
        self.assertEqual([r['id'] for r in self.done['results']['local']['rows'] if r['panels'][0]['spent']],['ub'])
        self.assertEqual(set(r['recall'] for r in self.done['diagnostic']['local']),{'H'})
    def test_controls(self):
        self.assertEqual(self.controls['counts'],{'possible':473,'plus':9})
        s=self.controls['scripts']
        self.assertTrue(s['familiar']['summary']['passed'])
        for name,delta in zip(('familiar','opposite','same','none'),(72,-72,0,0)):
            self.assertEqual(s[name]['summary']['metric']['delta'],delta)
    def test_decoder(self):
        self.assertEqual(legal('000000',True),'+~')
        self.assertEqual(legal('-',True),'')
        self.assertEqual(unpack([dict(zip('012-~',[0,0,0,1,0]))],False),'-')
        with self.assertRaises(ValueError):unpack([{'a':0}],True)
    def test_view(self):
        self.assertEqual((p.ROOT/'NOUS-71.html').read_bytes(),view71.offline(p.ROOT))
