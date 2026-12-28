import unittest
from dataclasses import replace
from nous.body import BodyMap,POLICIES
from nous.body_world import world,run,owner_ids,assess,paired,sense
from nous.body_audit import alternatives
from nous.body_view import presentation
from nous.experiment03 import maps,mirrors


class BodyTests(unittest.TestCase):
    def test_paired_worlds(self):
        for seed in range(10):
            w=world(seed)
            self.assertTrue(2<=len(owner_ids(w))<=4)
            self.assertTrue(65<=w.switches<=80)
            for p in POLICIES:
                standard=run(w,p)
                changed=run(w,p,w.victim)
                stats=assess(w,p,standard,changed)
                if p=="passive":
                    self.assertIsNone(stats["delay"])
                    self.assertEqual(standard,changed)
                else:
                    self.assertTrue(all(sum(a!=b for a,b in zip(r.cues,r.action.command))==1 for r in standard))

    def test_blind_replay_no_labels(self):
        w=world(13)
        m=BodyMap(10)
        for actual in run(w,"active",w.victim):
            d=m.choose(actual.cues,"active")
            self.assertEqual(d,actual.action)
            self.assertEqual(actual,m.observe(actual.cues,d,actual.motion))
            self.assertTrue(all(abs(sum(row)-1)<1e-10 for row in m.rows))

    def test_permutation_does_not_change_results(self):
        w=world(42)
        swapped=replace(w,objects=w.objects[::-1],disturbances=tuple(x[:10][::-1]+x[10:] for x in w.disturbances))
        for a,b in zip(run(w,"active"),run(swapped,"active")):
            self.assertEqual(a.action.command,b.action.command)
            self.assertEqual(a.inferred,b.inferred[::-1])

    def test_injected_leak_fails(self):
        w=world(42)
        n=run(w,"active")
        moved=run(w,"active",w.victim)
        moved[0]=replace(moved[0],motion=(1,)*10)
        with self.assertRaises(AssertionError):
            assess(w,"active",n,moved)

    def test_live_and_manual(self):
        p=presentation(42,"active","transfer")
        self.assertEqual((p["when"],p["probe"],p["alarm"]),(66,67,71))
        self.assertEqual(p["history"],presentation(42,"active","manual",9,66)["history"])
        self.assertEqual(p["history"][:66],presentation(42,"active","steady")["history"][:66])
        self.assertEqual(presentation(42,"passive","transfer")["alarm"],None)
        for target,when in [(4,50),(0,2),(1,145),(1,True),(False,50)]:
            with self.assertRaises(ValueError):
                presentation(42,"active","manual",target,when)
        with self.assertRaises(ValueError):
            presentation(42,"active","transfer",9,66)

    def test_indistinguishable_and_null(self):
        w=world(42)
        h,src=paired(w,"active")
        g,copy=paired(w,"active",True)
        self.assertNotEqual(src,copy)
        self.assertEqual(h,g)
        self.assertEqual(sense(42,h,src,True),sense(42,g,copy,True))
        for trace,original in ((h,src),(g,copy)):
            pair,log,result=sense(42,trace,original)
            self.assertEqual(set(pair),{src,copy})
            self.assertEqual(result,original)
            self.assertEqual(len(log),24)
            posterior,k=alternatives(pair,log)
            self.assertEqual(pair[k],original)
            self.assertAlmostEqual(sum(posterior[-1]),1.)
            self.assertEqual(alternatives(pair,sense(42,trace,original,True)[1])[1],2)

    def test_sensor_audit(self):
        w=world(43017)
        h,src=paired(w,"active")
        pair,log,binary=sense(43017,h,src,True)
        self.assertIsNotNone(binary)
        self.assertEqual(alternatives(pair,log)[1],2)

    def test_repeatable(self):
        self.assertEqual(maps(912,2,.1),maps(912,2,.1))
        self.assertEqual(mirrors(912,2),mirrors(912,2))
