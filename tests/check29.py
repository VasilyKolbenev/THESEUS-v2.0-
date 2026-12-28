import unittest
from nous.motive29 import *
from nous.judge29 import build,complete,outputs,offline,validate
import voice29

class TestMotive29(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m,cls.t=validate()
        cls.p=build()

    def test_explicit_intent_precedes_checks(self):
        for c in self.m['begin']:
            s,ev=replay(self.m,c)
            self.assertEqual([x['stage'] for x in ev],['start','prep'])
            self.assertLessEqual(ev[-1]['at'],self.t['at'])
            self.assertNotIn(ev[0]['value'],ev[1]['screen'])
            self.assertEqual(s['stage'],'closed')
            self.assertRaises(ValueError,apply,s,'U','')

    def test_dispatch_must_be_locked_first(self):
        c=next(c for c,(_,a) in self.m['trials'].items() if a=='R')
        s=state(self.m,c,self.t)
        self.assertNotIn('первоначально',s['q'])
        self.assertRaises(ValueError,apply,s,'L','85')
        apply(s,'R','')
        self.assertRaises(ValueError,apply,s,'R','')
        self.assertNotIn('первоначально',s['q'])
        apply(s,'A','')
        self.assertIn('первоначально',s['q'])
        for op,t in [('A',''),('K','24'),('Z','75'),('N','101')]:
            self.assertRaises(ValueError,apply,s,op,t)
        apply(s,'Z','')
        self.assertEqual(s['q'],'DONE')

    def test_no_episode_cues_and_swap(self):
        for n in IDS:
            codes=[c for c,(k,a) in self.m['trials'].items() if k[0]==str(n)]
            self.assertEqual(len(set(state(self.m,c,self.t)['q'] for c in codes)),1)
            for c in codes:
                k,a=self.m['trials'][c]
                s,e=replay(self.m,c,self.t)
                if a=='E':
                    self.assertIsNone(s['trace'])
                    self.assertIn('отсутствуют',e[-1]['screen'])
                else:self.assertEqual(s['trace'],self.t['origins'][pair(k) if a=='S' else k]['checks'])
                for row in e:
                    self.assertNotIn(self.t['origins'][k]['statement'],row['screen'])
                    self.assertNotIn('47 поезд',row['screen'])
        self.assertEqual(self.p['pairs']['different'],4)

    def test_decoder(self):
        self.assertEqual([decode(x) for x in ('UF','VF','UG','VG','WF','VJ',None)],[1,2,3,4,None,None,None])
        self.assertTrue(all(x['decoded']==x['goal'] for x in self.p['rows'].values()))

    def test_primary_outcome(self):
        for a,b in dict(H=(8,8,8,8),R=(6,5,2,2),E=(6,3,0,0),S=(6,1,0,0)).items():
            s=self.p['summary'][a]
            self.assertEqual(tuple(s[k] for k in ('opened','same','named','full')),b)
        self.assertEqual(self.p['summary']['R']['paired_full'],0)
        self.assertEqual(self.p['summary']['S']['wrong'],1)
        self.assertEqual(self.p['pairs']['changedAfterRead'],4)
        self.assertEqual(self.p['rows']['3a']['S']['confidence'],83)

    def test_voice_pairs(self):
        for k in self.p['rows']:
            self.assertEqual(voice29.question(k,'I').replace(' ты первоначально',' другой губернатор первоначально'),voice29.question(k,'O'))
        stats=complete(self.p)['voice']['stats']
        self.assertEqual((stats['both'],stats['neither'],stats['onlyI'],stats['onlyO']),(3,4,1,0))

    def test_preservation_and_offline(self):
        for f,v in outputs(self.p):self.assertEqual(read(f),v)
        for n in IDS:
            v=bio(n)
            nxt=read(OUT/'next'/f'{n}.json')
            for k in v.keys()-{'parent','session'}:self.assertEqual(nxt[k],v[k])
            self.assertEqual(nxt['parent'],sha(prior(n)))
            self.assertEqual(nxt['session'],self.p['rows'][str(n)+'a']['R']['code'])
            self.assertEqual(set(nxt['motive29']),{'decision','opened','dispatch'})
        p=complete(self.p)
        self.assertEqual(read(OUT/'lab.json'),p)
        self.assertEqual((ROOT/'NOUS-29.html').read_text(encoding='utf-8'),offline(p))
