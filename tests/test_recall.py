import csv
import json
import unittest
from concurrent.futures import ProcessPoolExecutor
from random import Random

from nous import experiment12 as ex, audit12 as audit
from nous.consequences import Table,RecallNous
from nous.dreaming import adjacent


def read(name):
    return json.loads((ex.OUT/(name+".json")).read_text(encoding="utf-8"))


class TestRecall(unittest.TestCase):
    def test_increments_only_and_order_at_ties(self):
        t=Table()
        state=(0,1,1)
        self.assertEqual(t.pick(state,(3,1,2,0),(1,3)),3)
        self.assertEqual(t.rows,{})
        t.observe(state,3,6)
        t.observe(state,0,-1,(7,))
        t.observe(state,0,-1,(8,))
        t.observe((7,),3,12)
        t.observe((8,),1,4)
        self.assertEqual(t.value(state,0,(1,3)),7)
        self.assertEqual(t.pick(state,(3,1,2,0),(1,3)),0)
        self.assertEqual(Table.restore(json.loads(json.dumps(t.export()))).rows,t.rows)

    def test_real_biography_and_split(self):
        a=ex.wake(42)
        self.assertEqual(json.loads(a.awakening()),read("awake-42"))
        self.assertEqual(a.decisions.rows,{})
        bank=ex.TaskBank(a,42)
        self.assertTrue(set(bank.test).isdisjoint(bank.train))
        rng=Random(892)
        overlap=0
        for _ in range(1200):
            q=bank.draw(rng,bank.test)
            trace=a.episodes[q.day_id] if q.night_id<0 else a.imagined[q.night_id]
            self.assertEqual(trace[0].room,a.episodes[q.day_id][0].room)
            self.assertIn(trace[0].room,bank.test)
            self.assertEqual(len(set(q.rooms)),2)
            self.assertEqual(q.rooms[q.correct],a.episodes[q.day_id][0].end)
            self.assertEqual(q.rooms[q.hint],trace[0].end)
            self.assertEqual(adjacent(tuple(t.shade for t in trace)),q.k)
            overlap+=q.night_id>=0 and q.hint==q.correct
        self.assertGreater(overlap,0)

    def test_no_hidden_state_and_frozen_policy(self):
        a=RecallNous.resume(json.dumps(read("trained-42")))
        before=a.checkpoint()
        self.assertEqual(json.loads(a.awakening()),read("awake-42"))
        sim=ex.TaskBank(a,42)
        p=ex.body(42)
        run=ex.frozen(a.decisions,p)
        rng=Random("12/exam/42")
        for sample in read("recall-42")["trials"]:
            q=sim.draw(rng,sim.test)
            for m in range(3):
                o=run(q,m)
                other=run(q._replace(day_id=0,night_id=-1,correct=q.correct^1),m)
                self.assertEqual((o.first,o.answer),(other.first,other.answer))
                flipped=run(q._replace(signal=q.signal^1),m)
                self.assertEqual(o.first,flipped.first)
                if o.first==p.sensor:
                    self.assertEqual(flipped.answer,o.flipped)
                else:
                    self.assertEqual(flipped.answer,o.answer)
                record=sample["modes"][m]
                self.assertEqual((o.first,o.answer,o.net),(record["first"],record["answer"],record["net"]))
                self.assertEqual(o.net,ex.pay(m,o.answer==q.correct)-(0 if o.first in p.ends else ex.COST[m]))
        self.assertEqual(before,a.checkpoint())
        with self.assertRaises(ValueError):
            RecallNous.resume('{"schema":"other"}')

    def test_demo_and_input(self):
        for seed in (None,True,False,-1,1000000,1.0,"42"):
            with self.assertRaises(ValueError):
                ex.rollout(seed)
        self.assertEqual(json.loads(json.dumps(ex.rollout(42,True))),read("recall-42"))
        self.assertEqual(ex.interval([],Random(5)),[None,None,None,0])

    def test_reproduce_both_series(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            for mod,fn,name in ((ex,ex.rollout,"experiment-12"),(audit,audit.audit,"audit-12")):
                rows=list(pool.map(fn,range(mod.FIRST,mod.FIRST+mod.GROUPS)))
                self.assertEqual(mod.summarize(rows),read(name))
                with (ex.OUT/(name+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                    saved=list(csv.DictReader(stream,delimiter=";"))
                self.assertEqual(saved,[{k:"" if v is None else str(v) for k,v in row.items()} for row in rows])
