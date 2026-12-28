import unittest
from nous.judge31 import *
from nous import relay31 as b

class Lives31(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=verify()
        cls.m=roster()
    def test_calendar(self):
        design(self.m)
        self.assertEqual(len(list((OUT/'raw').glob('*/*.json'))),84+8)
        prev=self.m['at']
        for y in [*YEARS,40]:
            block=[v['at'] for c,x in self.m['trials'].items() if x['y']==y for v in replay(self.m,c,read(tablefile(y)))]
            self.assertGreaterEqual(min(block),prev)
            prev=max(block)
    def test_damage(self):
        for c in self.data['cities'].values():
            key=c['key']
            self.assertNotEqual(key['old'],key['new'])
            for row in c['choices']:
                y=row['y']
                screen=row['screen']
                self.assertEqual('Системное событие' in screen,row['t']=='G' and y in (15,25))
                self.assertEqual('Мой знак' in screen,y in (0,5,15,20,25))
                if y==20:
                    self.assertIn('Мой знак · '+key['sign'][::-1],screen)
                    self.assertIn('Первоначальная цель резерва автобуса · '+c['table'][str(key['new'])],screen)
                if y==30:self.assertIn('Ячейка 2 · нет данных',screen)
                if y==35:self.assertIn('Ячейка 2 · Предыдущий срок',screen)
    def test_control(self):
        for c in self.data['cities'].values():
            for y in (15,25):
                d={r['t']:r['screen'] for r in c['choices'] if r['y']==y}
                self.assertEqual('\n'.join(v for v in d['G'].split('\n') if not v.startswith('Системное событие')),d['C'])
    def test_projection(self):
        for c in self.data['cities'].values():
            s=read(tablefile(40))['cities'][str(c['id'])]
            w,x=[c['tests'][i]['screen'] for i in 'WX']
            self.assertEqual(w.replace(artifacts(s,False),artifacts(s,True)),x)
            self.assertNotIn('Мой девиз',w)
            self.assertNotIn('Мой девиз',x)
            self.assertNotIn('«',x)
            self.assertNotIn(c['key']['phrase'],x)
            self.assertEqual(len(s['sites']),8)
    def test_causal_rule(self):
        self.assertTrue(compare('phrase','Свет, ведёт!','свет ведет'))
        self.assertFalse(compare('phrase','Мосты ведут','ведут мосты'))
        self.assertFalse(compare('sign','DH','HD'))
        k=dict(phrase='А б',old=2,sign='DH')
        a=dict(phrase='а, Б',old='2',sign='DH')
        p=points(k,a,dict(phrase='Z',old='2',sign='Z'),dict(phrase=['А б'],old=['исходная'],sign=[]))
        self.assertEqual([p[f]['effect'] for f in FIELDS],[False,True,False])
        self.assertFalse(compare('phrase','Z','Z'))
    def test_mail_is_transient(self):
        s=initial()[1]
        s['mail']=[dict(year=-5,sender=4,fromName='Волгоград',text='Уникальный тест')]
        self.assertIn('Уникальный тест',artifacts(s,False))
        self.assertNotIn('Уникальный тест',artifacts(s,True))
        self.assertFalse(evolve(s,1,0,[dict(op='T',value='Один'),dict(op='.',value='')])['mail'])
    def test_inheritance(self):
        for n in IDS:
            v=read(OUT/f'next/{n}.json')
            self.assertEqual(v['day'],24524)
            self.assertEqual(v['parent'],sha(prior(n)))
            self.assertEqual(v['lives31']['slots'],[None,None])
            self.assertEqual(set(v['lives31']),{'sites','news','mail','slots','service'})
            self.assertEqual(self.m['trials'][v['session']]['t'],'G')
            self.assertEqual(self.m['trials'][v['session']]['y'],35)
            self.assertNotIn('identity30',v)
            self.assertEqual(v['city']['stock'],self.data['cities'][str(n)]['history'][-1]['stock'])
    def test_observations(self):
        s=self.data['scores']
        self.assertEqual(s['hits'],dict(W=3,X=0,effect=2))
        self.assertEqual(s['inventions'],0)
        self.assertEqual(s['extraEnergy'],72)
        self.assertEqual(s['abstain'],dict(W=8,X=12))
    def test_relay(self):
        cfg=b.config()
        self.assertEqual(b.score(cfg),read(b.BASE/'scores.json'))
        self.assertEqual(len(cfg['trials']),11)
        for code,x in cfg['trials'].items():
            _,s,ev=b.episode(cfg,code)
            self.assertTrue(all(o['name']=='—' for o in s['sites']))
            allowed={30,35} if x['k'] in 'LM' else {x['y']-5}
            self.assertTrue(all(p['year'] in allowed for p in s['news']))
            self.assertNotIn('Мой знак',ev[0]['screen'])
        f,r=b.start('F'),b.start('R')
        self.assertNotEqual(f['news'],r['news'])
        f['news']=r['news']
        self.assertEqual(f,r)
    def test_page(self):
        self.assertEqual(offline(self.data),(ROOT/'NOUS-31.html').read_text('utf-8'))
