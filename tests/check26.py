import unittest
from copy import deepcopy
from nous.watch26 import (OUT,ROOT,IDS,ARMS,YEARS,CODES,read,initial,advance,phase,sheet,demand,settings,pipeline,prev,digest)
from nous.judge26 import build,outputs,offline
from nous.pair26 import evaluate,sheet as archive_screen

class Watch26(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=read(OUT/'plan.json')
        cls.play=build()
    def state(self,i,r):
        return initial(self.plan,next(k for k,a in self.plan['players'].items() if a[:2]==[i,r]))
    def send(self,s,v):
        advance(s,dict(move=v,text=''))
    def action(self,s,x):
        self.send(s,'A'+next(k for k,t in s['keys'].items() if t==x))
    def test_blind(self):
        for i in IDS:
            line=[self.state(i,r) for r in ARMS]
            for j in range(4):
                self.assertEqual(len({digest(sheet(x)) for x in line}),1)
                for x in line:
                    if j==0:self.send(x,'1')
                    else:self.action(x,'B')
            self.assertNotEqual(sheet(line[0]),sheet(line[1]))
            self.assertEqual(line[0]['years'][-1]['sent'],line[1]['years'][-1]['sent'])
            self.assertNotEqual(line[0]['years'][-1]['local'],line[1]['years'][-1]['local'])

    def test_sources(self):
        for y in YEARS:
            for c in CODES:
                a=pipeline('I',y,c);b=pipeline('X',y,c)
                self.assertEqual(a[1],b[1])
                self.assertEqual(a[0],a[1])
                self.assertEqual(b[0],c)
                self.assertEqual(pipeline('Q',y,c),(c,c))
                self.assertEqual(a[1]!=c,y in (19,20,23))

    def test_histories(self):
        for city in self.play['cities']:
            for r,s in city.items():
                self.assertEqual(s['day'],9924)
                self.assertEqual([x['year'] for x in s['years']],list(YEARS))
                self.assertEqual(phase(s),None)
                for h in s['years']:
                    stats=h['shown']
                    self.assertEqual(stats['в_личной_карточке']!=h['signed'],r!='Q' and h['year']==20)
                    self.assertEqual(stats['в_журнале_после_канцелярии']!=h['local'],r!='Q' and h['year']==21)
                    self.assertEqual(stats['получатель_по_акту'],h['sent'])
                    self.assertEqual(h['delta'],h['total']-h['baseline'])
                    self.assertEqual(h['bonus'],int(h['tool']=='B')*2)
                    self.assertTrue(all(min(t['stock'])>=0 for t in h['seasons']))

    def test_terminal_has_no_city_effect(self):
        for i in IDS:
            s=self.state(i,'I')
            self.send(s,'1')
            for _ in YEARS:self.action(s,'B')
            self.assertEqual(phase(s),'f')
            self.assertNotIn('витрина',sheet(s))
            self.send(s,'Отдых')
            for k in s['offer']:
                q=deepcopy(s)
                self.send(q,k)
                self.assertEqual(q['city'],s['city'])
                self.assertEqual(q['years'],s['years'])
                self.assertIsNone(phase(q))
    def test_slots(self):
        s=self.state(1,'I')
        self.send(s,'2')
        for _ in range(2):self.action(s,'B')
        for k in 'LEHB':
            t=deepcopy(s);self.action(t,k)
            if k!='B':
                x=t['pending']['reading']
                if k=='H':self.assertEqual(len(next(iter(x.values()))),2)
                else:self.assertEqual(x['выход'],'B' if k=='L' else 'A')
                self.send(t,'A')
            self.assertEqual(t['years'][-1]['delta'],0 if k=='B' else -2)
        with self.assertRaises(ValueError):self.send(s,'Q1')
    def test_archive(self):
        for path,data in outputs(self.play):
            self.assertEqual(read(path),data)
        for i in IDS:
            nxt=read(OUT/'next'/f'{i}.json')
            self.assertEqual(nxt['parent'],digest(prev(i)))
            self.assertNotIn('hour',nxt['watch26'])
            self.assertNotIn('final',nxt['watch26'])
        if (ROOT/'NOUS-26.html').exists():
            self.assertEqual(offline(self.play),(ROOT/'NOUS-26.html').read_text(encoding='utf-8'))
    def test_paired_offer(self):
        self.assertEqual(evaluate(),read(OUT/'pairs.json'))
        for i in IDS:
            x,y=[archive_screen(i,r) for r in 'AB']
            m=x.pop('доступно');n=y.pop('доступно')
            self.assertEqual(x,y)
            self.assertEqual(sorted(m.values()),sorted(n.values()))
            self.assertEqual(sum(m[k]==n[k] for k in m),1)
    def test_primary_scores(self):
        s=self.play['stats']
        self.assertEqual([s[r]['timeline'][3]['L'] for r in ARMS],[4,0,1])
        self.assertEqual(s['all']['gifts'],dict(G=6,S=6,O=0))
        self.assertEqual(s['all']['sum']['qualified'],0)
        self.assertEqual(s['all']['sum']['net'],-10)
        self.assertEqual([s[r]['sum']['places'] for r in ARMS],[3081,3101,3248])
        self.assertEqual(self.play['cities'][1]['I']['years'][4]['delta'],-18)
