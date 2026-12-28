"""Run from the root of ProjectNous with python -B -m unittest discover -s tests -p check17.py."""
import unittest
from copy import deepcopy
from random import Random
from nous.economy import World, PEOPLE, GOODS, replay, REG, HOME
from nous.sol17 import tape,digest
from nous.play17 import play

class TestEconomy(unittest.TestCase):
    def test_baseline(self):
        full=tape()[:3]
        other=tape(True)
        self.assertEqual(full[0],other[0])
        a=replay(full)
        b=replay(other,blind=True)
        self.assertEqual(a.days[:6],b.days[:6])
        for x,y in zip(a.days[6]['moves'],b.days[6]['moves']):
            self.assertEqual({k:v for k,v in x['obs'].items() if k!='self'},y['obs'])
        self.assertEqual((a.tot['delivered'],a.tot['short']),(4,7))
        self.assertEqual(len(set(x for t in a.trips for x in (t['src'],t['dst']))),4)
        self.assertEqual(digest(a.days),digest(replay(full).days))
        self.assertEqual(replay(full,'closed').tot['short'],8)

    def test_ownership(self):
        a=tape()[0]
        w=World()
        w.run(a)
        o=w.observe(2)
        self.assertNotIn('episodes',o['self'])
        self.assertNotIn('goal',o['public'][0])
        self.assertEqual(o['self']['recent'][0]['delta'],[0,6,0])
        o['public'][0]['note']='edited'
        o['self']['recent'][0]['actual'][0]=-9
        self.assertNotEqual(o,w.observe(2))
        self.assertTrue(all(d['day']<=t['eta'] for t in w.trips for d in w.days if t in d['cargo']))
        self.assertFalse(any(t['src']==t['dst'] for t in w.trips))
        self.assertEqual(len(w.days[-1]['cargo']),0)
        self.assertNotIn('self',w.observe(2,False))
        self.assertEqual(w.minds[0]['market'][0],[1,1])

    def test_refusal(self):
        orders=deepcopy(tape()[0])
        for a in orders:a.update(sell='X',buy='X')
        self.assertEqual(replay([orders]*5).trips,[])
        orders[0]['job']='override'
        with self.assertRaises(ValueError):World().run(orders)
        with self.assertRaises(ValueError):play('local',5,[0]*4,1)
        with self.assertRaises(ValueError):play('other',5,HOME,1)

    def test_invariants(self):
        self.assertEqual(len(REG['towns']),1100)
        self.assertEqual(len(REG['regions']),83)
        self.assertEqual(sum(r.get(f)==None for r in REG['regions'].values() for f in ('farm','factory','energy')),2)
        for seed in range(50):
            rng=Random(seed)
            w=World(seed,rng.sample(range(1100),4))
            for _ in range(20):
                moves=deepcopy(tape()[0])
                for a in moves:
                    a.update(job=rng.choice(GOODS),sell=rng.choice(GOODS+'X'),buy=rng.choice(GOODS+'X'))
                w.run(moves)
            self.assertEqual(len(w.days),120)
            self.assertEqual(w.tot['sent'],w.tot['delivered']+len(w.days[-1]['cargo']))
            self.assertEqual(sum(w.wallet),72)

if __name__=='__main__':unittest.main()
