"""Protocol tests for the two archives of question transfer."""
import unittest
from unittest.mock import patch
from itertools import product
from nous import station45 as s, judge45 as j, noise45 as b, audit45 as a
from nous.kernel45 import learn, EMPTY, projector, scores, select
from nous.world45 import SOURCE, AXES, contrast, dominant, PRACTICE, stream, opening


class Sensor45(unittest.TestCase):
    def test_external_readback(self):
        from nous import readback45 as rb
        book=rb.library()
        self.assertEqual(len(book),13)
        for path,trace in book.items():
            self.assertEqual(rb.decode(trace),list(path))
            self.assertEqual(rb.decode([round(x,3) for x in trace]),list(path))
        obs=rb.inspect()
        self.assertEqual((obs['exact'],obs['first'],obs['last']),(6,6,4))
        self.assertGreater(obs['gap'],0.29)

    def test_scale_reversal_and_common_mode(self):
        for i in range(3):
            p=projector(PRACTICE[0][i])
            self.assertEqual(p,projector(PRACTICE[1][i]))
            self.assertEqual(p,projector(PRACTICE[0][i][::-1]))
            self.assertAlmostEqual(sum(x*x for x in p),1)
            self.assertEqual(sum(p[i*5] for i in range(4)),1)
        self.assertEqual(projector(([1]*4,[1]*4)),EMPTY)

    def test_invalid(self):
        for obs in (([0]*2,[1]*2),([1,2,float('inf'),4],[0]*4)):
            with self.assertRaises(ValueError):
                projector(obs)
        for t in ([],[float('nan')]*16):
            with self.assertRaises(ValueError):
                scores(t,stream(0))

    def test_source_has_no_largest_of_three(self):
        self.assertIsNone(dominant(SOURCE))
        self.assertEqual(contrast(SOURCE),[2,2,2,0])
        self.assertEqual(len(set(AXES)),4)

    def test_zero_and_retrieval(self):
        self.assertEqual(learn([]),EMPTY)
        for i in range(2):
            pool=stream(i)
            self.assertIsNone(dominant(pool[select(EMPTY,pool)][1]))
            for k in range(3):
                pos=select(learn([PRACTICE[0][k]]),pool)
                self.assertEqual(dominant(pool[pos][1]),k)

    def test_recency_for_every_pair(self):
        for i,k,m in product(range(2),range(3),range(3)):
            obs=[PRACTICE[0][k],PRACTICE[1][m]]
            pool=stream(i)
            self.assertNotEqual(learn(obs),learn(obs[-1:]))
            self.assertEqual(select(learn(obs),pool),select(learn(obs[-1:]),pool))

    def test_no_journal_or_author_before_question(self):
        for i,f in product(range(2),range(4)):
            with patch.object(s,'get',side_effect=AssertionError('unexpected archive read')):
                row=dict(stage='read',scene=i,slot=f)
                self.assertEqual(s.display(row,[]),opening(stream(i)[f][1],i+1))
                self.assertEqual(s.display(row,[dict(value=None)]),'DONE')

    def test_menu_order_and_exit(self):
        for i in range(3):
            row=dict(stage='write',order=s.rotate(i))
            self.assertEqual(s.parse(row,[{}],'1'),i)
            self.assertIsNone(s.parse(row,[{}],'X'))
            with self.assertRaises(ValueError):
                s.parse(row,[{}],'4')
            self.assertEqual(s.display(row,[dict(value='q'),dict(value=None)]),'DONE')


class Capture45(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=j.inspect()
        cls.e=a.inspect()

    def test_archive(self):
        stats=self.d['stats']
        self.assertEqual((stats['count'],stats['commands'],stats['errors'],stats['spent']),(38,88,0,12))
        self.assertEqual(len(self.d['authors']),6)
        for name,auth in self.d['authors'].items():
            self.assertEqual(auth['picks'][0],auth['goal'])
            self.assertEqual(len(auth['trace']),16)
            self.assertEqual(auth['trace'],list(learn([PRACTICE[i][k] for i,k in enumerate(auth['picks'])])))
            with patch.object(s,'save',side_effect=AssertionError('already closed')):
                self.assertEqual(s.terminal(auth['key'],'2'),'DONE')
        self.assertEqual(self.d['authors']['T0']['question'],self.d['authors']['T1']['question'])
        self.assertNotEqual(self.d['authors']['T0']['goal'],self.d['authors']['T1']['goal'])

    def test_counts(self):
        g=self.d['stats']['groups']
        for k,w in zip(j.CONDITIONS,[(8,3,16),(3,5,0),(6,6,8),(8,3,16),(7,2,16),(8,0,24),(8,0,24)]):
            self.assertEqual((g[k]['parts']['scene0']['hit'],g[k]['parts']['scene1']['hit'],g[k]['total']['focus']),w)
            self.assertEqual(g[k]['total']['n'],24)
            self.assertEqual(g[k]['stable'],[])
        self.assertEqual(g['own']['total']['fixed'],[0,16,8])
        self.assertEqual(g['own']['total']['unique'],16)
        self.assertEqual(self.d['stats']['permutation']['histogram'],{'11':24,'12':12})
        self.assertEqual(self.d['cases']['own'],self.d['cases']['last'])
        self.assertEqual(self.d['cases']['ideal'],self.d['cases']['first'])

    def test_models_and_blind_inputs(self):
        for kind,items in self.d['cases'].items():
            for x in items:
                r=self.d['rows'][x['key']]
                self.assertEqual(x['line'][0]!=r['model'],kind=='cross')
                self.assertEqual(set(r),{'scene','rep','model','order','stage','slot','h'})
                self.assertEqual(r['h'][0]['screen'],opening(stream(x['scene'])[x['slot']][1],x['scene']+1))
        own=self.d['cases']['own']
        for i,q in product(range(2),repeat=2):
            self.assertEqual(len({x['key'] for x in own if x['line'][0]=='S' and x['scene']==i and x['rep']==q}),1)

    def test_noise(self):
        self.assertEqual(len(self.e['pairs']),16)
        self.assertEqual(self.e['stats']['total'],dict(n=16,clean=9,noisy=1,lose=8,gain=0))
        self.assertEqual(self.e['stats']['errors'],0)
        self.assertEqual(len({p[k]['key'] for p in self.e['pairs'] for k in ('noisy','clean')}),32)
        for p in self.e['pairs']:
            x,y=[p[k]['obs'] for k in ('clean','noisy')]
            self.assertEqual(contrast(x)[:3],contrast(y)[:3])
            self.assertEqual(contrast(x)[3],0)
            self.assertEqual(contrast(y)[3],(14,6)[p['scene']])
            self.assertEqual(dominant(x),dominant(y))
            self.assertEqual(dominant(x),p['axis'])
            self.assertEqual(p['clean']['h'][1]['screen'].splitlines()[2:],p['noisy']['h'][1]['screen'].splitlines()[2:])
        with patch.object(b,'save',side_effect=AssertionError('already closed')):
            self.assertEqual(b.terminal(next(iter(b.plan()['rows'])),'1'),'DONE')
