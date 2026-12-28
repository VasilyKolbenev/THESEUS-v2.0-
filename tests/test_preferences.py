import csv
import json
from concurrent.futures import ProcessPoolExecutor
from random import Random
import unittest

from nous import experiment14 as ex,audit14 as audit
from nous.preference import ChoiceRule,ValueNous,Offer


def read(name):
    return json.loads((ex.OUT/(name+".json")).read_text(encoding="utf-8"))


class TestValues(unittest.TestCase):
    def test_exact_clones_and_archive(self):
        raw=ex.origin(42)
        first=ValueNous.restore_life(raw)
        second=ValueNous.restore_life(raw)
        self.assertEqual(first.store_life(),second.store_life())
        self.assertEqual(json.loads(first.archive()),read("inquiry-42"))
        self.assertEqual(ex.vector(first.choice_rule),(.25,)*4)
        src=Random(76)
        days=[ex.scene(src) for _ in range(120)]
        ex.living(first,ex.STORE,days)
        self.assertEqual(second.turns,0)
        ex.living(second,ex.STORE,days)
        self.assertEqual(first.store_life(),second.store_life())
        self.assertEqual(ValueNous.restore_life(second.store_life()).store_life(),first.store_life())
        for k,name in enumerate(ex.TYPES):
            saved=ValueNous.restore_life(json.dumps(read("life-42-"+name)))
            self.assertEqual(saved.turns,ex.LIFE+ex.GARDEN)
            self.assertEqual(saved.estimates(0),ex.ZERO)
            self.assertEqual(saved.estimates(1),ex.ZERO)
            self.assertEqual(list(ex.vector(saved.choice_rule)),read("values-42")["lives"][k]["free"])

    def test_rewards_and_control(self):
        s=ex.Weather(0,1,1,0,ex.ZERO,ex.ORDER[0],.25)
        self.assertEqual(ex.consequences(0,s,(0,1)),(-1,-7,-7,-6))
        self.assertEqual(ex.consequences(1,s,(0,1)),(-13,-1,-13,-12))
        self.assertEqual(ex.consequences(2,s,(0,1)),(-9,-9,-1,-8))
        self.assertEqual(ex.consequences(2,s._replace(missing=0),(0,1)),(-1,-1,-1,0))
        self.assertEqual(ex.consequences(3,s,(0,1)),(-1,-1,-1,0))
        for k in range(3):
            self.assertEqual(sum(ex.climate(k,i)==k for i in range(10)),7)
        a=ValueNous.restore_life(ex.origin(42))
        b=ValueNous.restore_life(ex.origin(42))
        audit.reciprocal_control(a,[s])
        ex.living(b,ex.REST,[s])
        self.assertEqual(a.store_life(),b.store_life())

    def test_gradient_and_permutations(self):
        jobs=(Offer(0,0,1),Offer(2,1,0),Offer(2,0,2),Offer(3,0,0))
        from math import log
        rule=ChoiceRule([.1,-.2,.3,.2,.1,-.8])
        original=rule.w[:]
        probs=rule.probabilities(jobs)
        rule.adjust(jobs,probs,1,1,rate=1)
        for i in range(6):
            def logp(step):
                weights=original.copy()
                weights[i]+=step
                return log(ChoiceRule(weights).probabilities(jobs)[1])
            self.assertAlmostEqual(rule.w[i]-original[i],(logp(1e-6)-logp(-1e-6))/2e-6,places=7)
        for order in ex.ORDER:
            self.assertEqual(ex.vector(rule,order=order),ex.vector(rule))
        self.assertAlmostEqual(sum(ex.vector(rule)),1.)

    def test_garden_and_reset(self):
        a=ValueNous.restore_life(ex.origin(42))
        src=Random(84)
        ex.living(a,ex.READ,[ex.scene(src) for _ in range(500)])
        before=a.choice_rule.w[:]
        days=[ex.scene(src) for _ in range(1000)]
        ex.garden(a,days)
        self.assertEqual(a.choice_rule.w,before)
        self.assertEqual(a.estimates(1),ex.ZERO)
        ex.garden(a,days,charge=ex.READ)
        self.assertNotEqual(a.choice_rule.w,before)
        self.assertEqual(a.estimates(1),(0,-1,0,0))

    def test_inputs_and_example(self):
        for bad in (True,False,-1,1000000,1.0,None,"42"):
            with self.assertRaises(ValueError):
                ex.one_family(bad)
        self.assertEqual(json.loads(json.dumps(ex.one_family(42,True))),read("values-42"))

    def test_series(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            for mod,fn,name in ((ex,ex.one_family,"experiment-14"),(audit,audit.trial,"audit-14")):
                rows=list(pool.map(fn,range(mod.FIRST,mod.FIRST+mod.GROUPS)))
                self.assertEqual(mod.summary(rows),read(name))
                with (ex.OUT/(name+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                    saved=list(csv.DictReader(stream,delimiter=";"))
                self.assertEqual(saved,[{k:str(v) for k,v in row.items()} for row in rows])
