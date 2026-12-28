import csv
import json
from concurrent.futures import ProcessPoolExecutor
from random import Random
import unittest

from nous import experiment15 as ex,audit15 as audit
from nous.social import SocialNous


def read(name):
    return json.loads((ex.OUT/(name+".json")).read_text(encoding="utf-8"))


class TestSociety(unittest.TestCase):
    def test_schedules(self):
        edges=[]
        for schedule in ex.KNOWN+ex.NEW:
            self.assertEqual(sorted(x for pair in schedule for x in pair),list(range(4)))
            edges.extend(schedule)
        self.assertEqual(set(edges),{(i,j) for i in ex.IDS for j in ex.IDS if i!=j})
        self.assertEqual(len(edges),12)
        for k,layouts in enumerate(ex.LAYOUTS):
            self.assertEqual(len({u for u,v in layouts}),12)
            for u,v in layouts:
                self.assertEqual(ex.parity(u),k)
                self.assertEqual(ex.parity(v),k)
                self.assertTrue(all(x!=y for x,y in zip(u,v)))

    def test_archives_and_frozen_memory(self):
        original=ex.residents(42)
        room,_,_,_=ex.trained(42)
        for j,a in enumerate(room.people):
            raw=a.store_social()
            saved=read("society-42-"+ex.TYPES[j])
            self.assertEqual(saved,json.loads(raw))
            self.assertEqual(SocialNous.restore_social(raw).store_social(),raw)
            self.assertEqual(a.store_life(),original[j].store_life())
            self.assertEqual(a.turns,9200)
            self.assertEqual(a.games,ex.TRAIN)
            self.assertEqual(len(a.recent_social),128)
            self.assertEqual({sum(sum(c[0]) for c in track) for track in a.counts},{ex.WATCH})
        with self.assertRaises(ValueError):
            SocialNous.restore_social(original[0].store_life())

    def test_counterfactual(self):
        room=ex.Room(42,ex.residents(42))
        room.watch(Random(7))
        room.prepare()
        before=[a.store_social() for a in room.people]
        # With untrained constant outputs all signal interventions are identical.
        m,_=ex.evaluate(room,Random(9),ex.NEW)
        for key in ("constant","flip","shuffle","now"):
            self.assertEqual(m[key],m["pair"])
        self.assertEqual(m["both"],m["shuffled_both"])
        room.watch(Random(6),True)
        self.assertEqual([a.store_social() for a in room.people],before)
        for j,a in enumerate(room.people):
            self.assertEqual({x for (i,_),p in room.wires.items() if i==j for x in p},set(range(6)))
            self.assertEqual(a.rule(0),[0,0])

    def test_exact_episode(self):
        for bad in (True,False,-1,1000000,1.0,None,"42"):
            with self.assertRaises(ValueError):
                ex.simulate(bad)
        d=ex.simulate(42,True)
        self.assertEqual(json.loads(json.dumps(d)),read("society-42"))
        self.assertEqual(len(d["views"]),24)
        self.assertEqual(len(d["links"]),12)
        for i,f in enumerate(d["frames"]):
            self.assertEqual(f["t"],(i%24)//2+1)
            self.assertEqual(f["bit"],f["bits"][f["pred"]])
            self.assertEqual(f["sign"],d["rules"][f["i"]]["send"][f["bit"]])
            self.assertEqual(f["lever"],d["rules"][f["j"]]["read"][f["sign"]])
            if f["track"]==f["live"]:
                self.assertEqual(f["truth"],f["bits"][f["actual"]])

    def test_responsive_duplicate(self):
        d=audit.Detector()
        for s in [0,1]*3:
            d.see(s,[1-s,0,1-s])
        self.assertEqual(d.select([1,2]),2)
        self.assertEqual(d.strength(0),d.strength(2))
        self.assertEqual(d.select([2,0]),0)

    def test_series(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            for mod,fn,name in ((ex,ex.simulate,"experiment-15"),(audit,audit.trial,"audit-15")):
                rows=list(pool.map(fn,range(mod.FIRST,mod.FIRST+mod.GROUPS)))
                if mod is audit:
                    rows=mod.cross(rows)
                self.assertEqual(mod.summary(rows),read(name))
                with (ex.OUT/(name+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                    saved=list(csv.DictReader(stream,delimiter=";"))
                self.assertEqual(saved,[{k:str(v) for k,v in row.items()} for row in rows])
