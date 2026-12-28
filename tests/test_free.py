import json
import unittest
from dataclasses import replace
from pathlib import Path
from nous.motives import Navigator,BASELINES,BRANCHES
from nous.freeworld import (make_world,initial,advance,continuation,story,
                            calibration,execute,LENGTH,FORK,WIDTH)
from nous.experiment04 import metrics,period,series
from nous.audit04 import violations,compare
from nous.free_view import presentation


class FreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w=make_world(42)

    def test_map_rules(self):
        for seed in range(50000,50016):
            w=make_world(seed)
            g=w.layout
            self.assertEqual(len(g.floor),61)
            self.assertEqual(len({w.start,w.battery,w.coolant,w.replacement}),4)
            self.assertGreaterEqual(g.dist[w.start][w.battery],3)
            self.assertGreaterEqual(g.dist[w.start][w.coolant],3)
            self.assertGreaterEqual(g.dist[w.coolant][w.battery],6)
            for i in g.floor:
                for j in g.floor:
                    if i==j:
                        continue
                    k=g.first[i][j]
                    self.assertIn(k,g.neighbors[i])
                    self.assertEqual(g.dist[k][j]+1,g.dist[i][j])

    def test_motor_transfer(self):
        model,real=calibration()
        self.assertEqual(model,((0,-1),(2,1)))
        m=Navigator(self.w.layout,model)
        for v in m.layout.floor:
            for dst in (v,)+m.layout.neighbors[v]:
                self.assertEqual(execute(m.layout,v,m.command(v,dst),real),dst)

    def test_ties_and_no_forced_action(self):
        w=self.w
        self.assertEqual({s.cell for s in story(w,42,"still")},{w.start})
        self.assertGreater(len({s.cell for s in story(w,42,"chance")}),10)
        state=initial(w,42)
        self.assertEqual(advance(w,state,"still",120)[-1].charge,0)
        self.assertGreater(len({x.cell for x in advance(w,state,"chance",100)}),2)

    def test_clone_branches_and_memory(self):
        start=initial(self.w,42)
        prefix=advance(self.w,start,"combined",FORK)
        snapshot=start.mind.memory.counts.copy()
        for policy in ("combined",*BRANCHES):
            tail=continuation(self.w,start,policy)
            self.assertEqual(start.mind.memory.counts,snapshot)
            self.assertEqual(prefix+tail,story(self.w,42,policy))
            if policy=="off":
                self.assertTrue(all(x.cell==prefix[-1].cell for x in tail))
        self.assertEqual(prefix,story(self.w,42,"review")[:FORK])

    def test_blind_replay_no_resource_coordinates(self):
        w=self.w
        data=story(w,42,"combined")
        agent=Navigator(w.layout,calibration()[0])
        at,e,c=w.start,100,100
        agent.memory.observe(at,0)
        for actual in data:
            choice=agent.choose(at,e,c,"combined")
            self.assertEqual(choice.goal,actual.goal)
            self.assertEqual(agent.command(at,choice.next_cell),actual.command)
            at,e,c=actual.cell,actual.charge,actual.cooling
            agent.memory.observe(at,actual.observed)

    def test_change_in_hidden_site_is_unobservable_until_visit(self):
        w=self.w
        other=replace(w,battery=w.replacement)
        a,b=story(w,42,"combined"),story(other,42,"combined")
        k=next(i for i,s in enumerate(a) if s.cell in (w.battery,w.replacement))
        self.assertEqual(a[:k],b[:k])
        self.assertEqual(a[k].command,b[k].command)
        self.assertNotEqual(a[k].observed,b[k].observed)

    def test_one_step_cooling_probe(self):
        r=presentation(42,"combined")
        p=r["probe"]
        self.assertEqual((p["turn"],p["actual"]),(4974,48))
        self.assertEqual(p["choices"][48],(r["history"][4974][0],r["cooling"]))
        self.assertEqual(p["choices"][50],(p["cell"],p["cell"]))
        self.assertEqual(len(p["choices"]),101)
        self.assertIsNone(presentation(42,"still")["probe"])

    def test_after_surprise(self):
        info=compare(42)
        self.assertEqual(info["trigger"],2519)
        self.assertEqual(info["review_found"],34)
        self.assertIsNone(info["base_found"])
        self.assertEqual(violations(self.w,story(self.w,42,"combined")),[])

    def test_period_excludes_rest(self):
        self.assertIsNone(period([1]*1000))
        self.assertEqual(period([0,2]*500),2)
        self.assertIsNone(period([0,2]*499+[1,1]))
        r=presentation(42,"combined")
        self.assertEqual(r["metrics"]["period"],53)
        self.assertEqual(r["full"],89)
        self.assertEqual(len(r["history"]),5000)
        self.assertEqual(r["history"][-1][0],r["history"][-54][0])
        for seed in (-2,1234567,True,"42"):
            with self.assertRaises(ValueError):
                presentation(seed,"combined")
        with self.assertRaises(ValueError):
            presentation(42,"unknown")
