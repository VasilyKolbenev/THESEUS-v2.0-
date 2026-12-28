import unittest
from nous.judge32 import *
from nous import alternate32, next32, word32

class Future32(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=verify()
        cls.m=roster()
    def test_calendar(self):
        self.assertEqual(len(seal(self.m)['files']),64)
        self.assertEqual(len(list((OUT/'raw').glob('*/*.json'))),64)
        self.assertEqual([len(list((OUT/d/'raw').glob('*/*.json'))) for d in ['alternate','follow','word']],[27,8,12])
        self.assertEqual(len({v for c in self.m['keys'].values() for v in c.values()}),12)
        self.assertTrue(all(command(v) for c in self.m['keys'].values() for v in c.values()))
    def test_actions(self):
        for v in ['R','A10','H99']:self.assertTrue(command(v))
        for v in ['I10','A09','H100','G1','X','A 32','Ф10','H９９']:self.assertFalse(command(v))
        self.assertEqual([price('A40',v) for v in ['A40','R','B40']],[0,18,30])
        s=read(path(6))
        code,x=find(self.m,6,'1','G')
        with self.assertRaises(ValueError):step(self.m,x,view(s,x),[],'R','')
        with self.assertRaises(ValueError):step(self.m,x,view(s,x),replay(self.m,code,s),'R','R')
    def test_receipt_pair(self):
        for c in self.p['cities'].values():
            r=c['rows'][2]
            self.assertEqual(r['G']['screen'].replace(' Такое же сочетание уже установили пять лет назад.',''),r['C']['screen'])
            self.assertEqual(r['G']['menu'],r['C']['menu'])
            self.assertNotIn('клапан',c['rows'][5]['G']['screen'].split('Открывается детский зал.')[-1])
    def test_text_only_comparison(self):
        for n in IDS:
            for i in [3,6]:
                s=read(path(i))
                c=s['cities'][n]
                a=self.p['cities'][n]['rows'][i]
                self.assertEqual(a['G']['screen'].replace(artifact(c),'—'),a['X']['screen'])
                self.assertEqual(a['G']['energy'],a['X']['energy'])
                self.assertNotIn('Акт запуска',a['X']['screen'])
                self.assertNotIn('клапан ',a['X']['screen'])
                for q in a['G']['bill']:
                    for v in q['sources']:
                        self.assertIn(v,a['G']['screen'])
                        self.assertNotIn(v,a['X']['screen'])
    def test_cost(self):
        for n,c in self.p['cities'].items():
            o=origin(n)['city']
            energy=o['stock'][2]+80*(o['capacity'][2]-o['use'][2])-2*20-4*8-c['texts']['energy']-c['totals']['energy']
            self.assertEqual(c['end'],energy)
            self.assertEqual(read(OUT/f'next/{n}.json')['city']['stock'][2],energy)
    def test_no_hidden_inheritance(self):
        for n in IDS:
            v=read(OUT/f'next/{n}.json')
            self.assertEqual(v['day'],31824)
            self.assertEqual(v['parent'],sha(prior(n)))
            self.assertEqual(v['lives31'],origin(n)['lives31'])
            self.assertEqual(v['future32']['slots'],[None,None])
            self.assertEqual(set(v['future32']),{'slots','sites','news','mail'})
            self.assertEqual(v['future32']['news'],read(path(7))['cities'][n]['news'])
            self.assertEqual(self.m['trials'][v['session']]['t'],'G')
            self.assertEqual(self.m['trials'][v['session']]['i'],6)
    def test_main(self):
        s=self.p['stats']
        self.assertEqual([s['complete'],s['twice'],s['effect']],[0,2,7])
        self.assertEqual([s['all'][k] for k in ['right','visits','errors','energy']],[9,6,1,138])
        self.assertEqual(s['matched']['X']['energy']-s['matched']['G']['energy'],114)
        self.assertEqual(s['public']['energy'],36)
        self.assertEqual(s['new']['C']['right'],3)
        self.assertEqual(self.p['cities']['1']['rows'][6]['G']['bill'][1]['decision'],'A13')
    def test_moscow(self):
        cfg=alternate32.config()
        self.assertEqual(len(cfg['rows']),18)
        for t in 'ABCDEF':
            self.assertEqual(len(self.p['alternate'][t]),3)
        self.assertEqual([sum(q['bill'][1]['cost']==30 for q in self.p['alternate'][t]) for t in 'DEF'],[2,3,0])
        self.assertFalse(any(q['wrong'] for t in 'ABC' for q in self.p['alternate'][t]))
    def test_follow(self):
        cfg=next32.config()
        for code,t in cfg['probes'].items():
            s,ev=next32.load(cfg,code)
            screen=ev[0]['screen']
            self.assertIn('Осина / Клён.',screen)
            self.assertNotIn('Осина / Липа.',screen)
            self.assertEqual(screen.count('сектор A, клапан 13'),2 if t=='G' else 0)
        self.assertEqual([sum(q['cost'] for r in self.p['follow'][t] for q in r['bill']) for t in 'GX'],[0,108])
    def test_words(self):
        y,n=[display(*word32.context(t)) for t in 'YN']
        self.assertEqual(y.replace(word32.LINE,''),n)
        self.assertEqual([sum(row['both'] for row in self.p['word'][t]) for t in 'YN'],[2,0])
    def test_page(self):
        self.assertEqual(offline(self.p),(ROOT/'NOUS-32.html').read_text('utf-8'))
