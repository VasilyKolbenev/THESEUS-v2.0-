import json
import unittest
from math import exp
from random import Random

from nous.flow4 import C, U, D, CUT, Episode, direct, flow, live, posterior
from nous.flow4_bench import verify, same, generate, N


class FlowTests(unittest.TestCase):
    def test_composition(self):
        rng = Random(400)
        for _ in range(120):
            a, b = 4*rng.random(), 4*rng.random()
            r, u = rng.random(), rng.random()
            for x, y in zip(flow(r,u,a+b), flow(*flow(r,u,a), b)):
                self.assertAlmostEqual(x, y, places=13)

    def test_zero_and_end(self):
        self.assertEqual(flow(1.,0.,0.),(1.,0.))
        for x in flow(1.,0.,D):
            self.assertAlmostEqual(x, U)
        self.assertEqual(live(1,strength=0).fired, None)
        self.assertEqual(live(C/U).fired, D)
        self.assertEqual(direct(C/U), D)
        self.assertIsNone(live(C/U-1e-5).fired)
        self.assertIsNone(Episode.open(1).advance(CUT).fired)

    def test_clock(self):
        for k in range(17):
            q=posterior(k)
            self.assertEqual(live(q).fired is not None, k>=10)
            for steps in (1,5,32,301):
                for update in (None, q, 1-q):
                    x=live(q, update, ticks=steps)
                    self.assertTrue(same(x.fired, direct(q, update)))
                    if x.fired is not None:
                        self.assertAlmostEqual(x.q*flow(1.,0.,x.fired)[1], C, places=10)

    def test_random_strength(self):
        rng=Random(401)
        for _ in range(80):
            q,q2,r=rng.random(),rng.random(),rng.random()
            self.assertTrue(same(live(q,q2,r).fired, direct(q,q2,r)))

    def test_snapshot_and_forks(self):
        x=Episode.open(posterior(13)).advance(CUT)
        y=Episode(**json.loads(json.dumps(x.snapshot())))
        self.assertEqual(x,y)
        self.assertIsNone(y.observe(1-y.q).advance(D).fired)
        a=x.advance(2.)
        self.assertAlmostEqual(a.fired, 1.4301429282)
        self.assertEqual(a.observe(0.).advance(D).fired,a.fired)
        self.assertIsNone(x.fired)
        self.assertEqual(Episode.open(0.).advance(2.).observe(1).fired,2.)

    def test_inputs(self):
        for k in [-1, 17, False, 2.5]:
            with self.assertRaises(ValueError):
                posterior(k)
        for x in [-1.,1.4,float('nan')]:
            with self.assertRaises(ValueError):
                Episode.open(x)
        for t in (D+.1, .2, float('nan')):
            with self.assertRaises(ValueError):
                Episode.open(1).advance(CUT).advance(t)

    def test_pair_design(self):
        a,b = generate(2, False),generate(2, True)
        self.assertEqual(len(a),2*N)
        for i in range(0,len(a),2):
            self.assertEqual({a[i][2],a[i+1][2]}, {.2,.8})
        self.assertEqual([x[0] for x in a], [x[0] for x in b])

    def test_stored_data(self):
        d=verify()
        for key in "SR":
            a=d[key]
            self.assertEqual(a["n"], 2*N)
            out=a["results"]
            self.assertEqual(out['flow'],out['table'])
            self.assertEqual(out['cut']['brier'],out['flow']['brier'])
            self.assertEqual(out['cut']['loss'],out['public']['loss'])
            self.assertLess(a["max_time_error"],1e-8)
            self.assertEqual(a["check"]["replay"],0)
            for m in out.values():
                self.assertEqual(m['useful']+m['miss'], a['errors'])
                self.assertEqual(m['useful']+m['false'], m['buy'])
                self.assertAlmostEqual(m['loss'],(C*m['buy']+U*m['miss'])/a['n'])
        self.assertGreater(d["S"]["difference"]["loss"][1],0)
        self.assertLess(d["R"]["difference"]["loss"][2],0)


if __name__=="__main__":
    unittest.main()
