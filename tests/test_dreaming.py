import csv
import json
import unittest
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from random import Random

from nous import experiment11 as ex, audit11 as audit
from nous.dreaming import COUNT, WIDTH, catalog, consolidate, path, spans
from nous.dream_agent import DreamNous


def read(name):
    return json.loads((ex.OUT / (name+".json")).read_text(encoding="utf-8"))


class DreamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo=ex.examine(42,True)
        cls.graph=ex.maze(42)
        cls.entropy=Random("11/sleep/42").getrandbits(64)

    def test_seed_and_repetition(self):
        for bad in (True,False,-1,1000000,0.0,None,"1"):
            with self.assertRaises(ValueError):
                ex.examine(bad)
        self.assertEqual(json.loads(json.dumps(self.demo)),read("dreams-42"))
        self.assertEqual(self.demo["stats"],ex.examine(42))
        self.assertNotEqual(ex.maze(43),self.graph)

    def test_offline_learning_survives_restart(self):
        episodes,agent=ex.day(42,self.graph)
        self.assertEqual((agent.workspace.steps,len(agent.journal)),(816,1040))
        self.assertEqual(ex.remembered(episodes[:COUNT]),self.graph)
        self.assertEqual(ex.remembered(episodes[COUNT:]),self.graph)
        prior=agent.snapshot()
        self.assertIsNone(agent.choose(10,15))
        dreams=agent.rehearse(self.entropy)
        self.assertEqual(prior,agent.snapshot())
        self.assertEqual(len(dreams),COUNT)
        self.assertEqual(json.loads(agent.awakening()),read("awake-42"))
        other=DreamNous.resume_awake(agent.awakening())
        self.assertEqual(other.episodes,episodes)
        self.assertEqual(other.imagined,dreams)
        self.assertEqual(other.navigation.rows,agent.navigation.rows)
        self.assertEqual(other.navigation.updates,288)
        self.assertEqual(other.origin_score((1,2,2,1)),agent.origin_score((1,2,2,1)))
        self.assertEqual(ex.travel(self.graph,other,10,15),(10,20,18,5,15))
        with self.assertRaises(ValueError):
            DreamNous.resume_awake('{}')

    def test_no_invented_edges_and_transfer(self):
        episodes,agent=ex.day(42,self.graph)
        dreams,plans,orders=consolidate(episodes,self.entropy)
        self.assertEqual(dreams,agent.rehearse(self.entropy))
        self.assertEqual(plans["dream"].rows,agent.navigation.rows)
        self.assertEqual(Counter(orders["dream"]),Counter(orders["shuffle"]))
        self.assertEqual(self.demo["updates"],dict(rest=0,dream=288,replay=288,shuffle=288))
        self.assertEqual(len(set(x for row in catalog(episodes).values() for x in row)),3)
        seen=set().union(*(spans(s) for s in episodes))
        imagined=set().union(*(spans(s) for s in dreams))
        for s,d in zip(dreams,self.demo["dreams"],strict=True):
            self.assertEqual(len(s),WIDTH)
            self.assertTrue(all(x.end==y.room for x,y in zip(s,s[1:])))
            self.assertEqual(path(s),d["rooms"])
            for x,(i,j) in zip(s,d["parents"],strict=True):
                self.assertIs(x,episodes[i][j])
                self.assertEqual(self.graph[x.room][x.door],x.end)
        for q in self.demo["questions"]:
            pair=q["start"],q["goal"]
            self.assertNotIn(pair,seen)
            self.assertEqual(q["seen"],pair in imagined)
            self.assertGreaterEqual(len(q["best"]),4)
            self.assertIn("search",q["exact"])
            self.assertNotIn("rest",q["solved"])

    def test_source_controls(self):
        gallery=self.demo["gallery"]
        for name,rows in gallery.items():
            self.assertEqual(len(rows),144)
            for i in range(COUNT):
                a,b=sorted((r for r in rows if r["pair"]==i),key=lambda r:r["actual"])
                self.assertFalse(a["actual"])
                self.assertTrue(b["actual"])
                if name!="free":
                    self.assertEqual(a["rooms"],b["rooms"])
                    self.assertEqual(a["doors"],b["doors"])
                if name=="clone":
                    self.assertEqual(a["shades"],b["shades"])
                    self.assertEqual(a["score"],b["score"])
                if name=="none":
                    self.assertEqual((a["score"],b["score"]),(.5,.5))
        self.assertEqual(self.demo["stats"]["clone_acc"],.5)
        self.assertEqual(self.demo["stats"]["none_acc"],.5)

    def test_independent_reproduction_of_both_series(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            for mod,fn,summarize,name in ((ex,ex.examine,ex.summary,"experiment-11"),
                                          (audit,audit.audit,audit.summarize,"audit-11")):
                rows=list(pool.map(fn,range(mod.FIRST,mod.FIRST+mod.GROUPS)))
                self.assertEqual(summarize(rows),read(name))
                with (ex.OUT/(name+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                    saved=list(csv.DictReader(stream,delimiter=";"))
                self.assertEqual(saved,[{k:str(v) for k,v in row.items()} for row in rows])
