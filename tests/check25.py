import unittest
from copy import deepcopy
from nous.echo25 import read,OUT,CITIES,echo,panel,screen,intervention,validate,dispatch
from nous.judge25 import check
from nous.probe25 import D,signal,score
from nous.audit25 import complete,offline,ROOT,cheapest

class Echo25(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=check()
        cls.probe=read(D/'plan.json')
        cls.play=complete()

    def test_blind_counterfactual(self):
        for i in CITIES:
            m2=deepcopy(self.m)
            m2['coins'][str(i)][0]=[1-v for v in m2['coins'][str(i)][0]]
            for r in 'BC':
                self.assertEqual(screen(m2,i,r,'t'),screen(self.m,i,r,'t'))
            self.assertNotEqual(screen(m2,i,'P','t'),screen(self.m,i,'P','t'))
            for v,w in zip(intervention(m2,i),intervention(self.m,i)):
                self.assertEqual(v['changed']+w['changed'],1)
                self.assertNotEqual(v['onlyOwn'],v['onlyBoard'])

    def test_trace_is_sufficient(self):
        for s in (0,1):
            for x in 'AB':
                for y in 'AB':
                    choice,t=panel(s,x,y,'RMK')
                    self.assertIn('K',t)
                    self.assertEqual(len(t),2)
                    self.assertEqual(choice, y if 'R' in t else x)
                    self.assertEqual(choice, y if s else x)
        for i in CITIES:
            self.assertEqual(screen(self.m,i,'P','t')['строки'],screen(self.m,i,'O','t')['строки'])

    def test_splits(self):
        for i in CITIES:
            public,left,right=[dispatch(self.m,i,r) for r in 'PBC']
            self.assertEqual(sum(a!=b for a,b in zip(public,left)),8)
            for x,y,z in zip(public,left,right):
                self.assertEqual(x[2:],y[2:])
                self.assertEqual(x[2:],z[2:])
                self.assertEqual({y[1],z[1]},set('AB'))
            for k in [False,True]:
                records=echo(self.m,i,k)
                for e in records:
                    self.assertEqual(len(set(e['refs'])),3 if e['kind']=='new' else 1)
                    if e['kind']!='new':
                        self.assertEqual(e['refs'][0],e['mine' if e['kind']=='self' else 'peer'])
                self.assertEqual(sum(x['kind']=='new' for x in records),4)
            x,y=[screen(self.m,i,r,'e') for r in 'BC']
            for row in (x,y):
                row.pop('дежурный_журнал',None)
            self.assertEqual(x,y)

    def test_informative_probe(self):
        for i in CITIES:
            for a in ('S','D','W','AA','BB','AB','BA'):
                x,y=[signal(self.probe,i,r,a) for r in 'PM']
                self.assertEqual(x!=y,a in ('AB','BA'))
            self.assertEqual(screen(self.m,i,'P','a')['рейсы'],screen(self.m,i,'O','p')['рейсы'])
        for row in score():
            self.assertTrue(all(x!=y for x,y in zip(row['P']['truth'],row['M']['truth'])))

    def test_regression(self):
        a=self.play['stats']
        self.assertEqual([a['panel'][r] for r in 'PBCO'],[95,45,48,93])
        self.assertEqual(a['panel']['traceRead'],94)
        self.assertEqual(a['choice']['pairs'],[58,0,2,4])
        self.assertEqual(a['market']['optimal'],48)
        self.assertEqual(self.play['additional']['rule']['flip'],61)
        self.assertEqual(cheapest([1,'A',75,'B',75,'B',0]),None)
        self.assertEqual(cheapest([1,'A',75,'B',75,'B',1]),'B')
        self.assertEqual(cheapest([1,'A',75,'B',75,'B',1],True),'B')

    def test_actions_and_replay(self):
        for k,s in [('t','0'*23),('t','K'*24),('a','ABC'),('r','LL')]:
            with self.assertRaises(ValueError):
                validate(k,s)
        self.assertEqual(read(OUT/'review.json'),self.play)
        self.assertEqual(offline(self.play),(ROOT/'NOUS-25.html').read_text(encoding='utf-8'))
