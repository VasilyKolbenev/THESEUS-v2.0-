import csv
import json
import unittest
from nous import experiment06 as lab
from nous import audit06
from nous.doubt import (PATTERNS,PRIOR,BONUS,drift,leading,posterior,matches,probe)
from nous.doubt_view import inspect


class ReflectionTests(unittest.TestCase):
    def test_all_possible_plans(self):
        w,m,k,_,_,_=lab.setup(63007)
        self.assertEqual(len(PATTERNS),244)
        self.assertAlmostEqual(sum(PRIOR),1)
        self.assertIn((0,0,()),k.routes)
        self.assertEqual(len({x for x,c,p in k.routes}),len(k.routes))
        for mask,cost,order in k.routes:
            self.assertEqual(mask,sum(1<<w.wiring[i] for i in order))
            self.assertLessEqual(cost-3*len(order),40)
        self.assertEqual(len(m.links),5)

    def test_no_access_to_day_of_change(self):
        # Even if the law differs from day one, action and predictions agree
        # through the first different observation.
        env=list(lab.setup(42))
        env[3]=1
        normal=lab.branch(env,"normal","active",True)[1]
        free=lab.branch(env,"free","active",True)[1]
        for a,b in zip(normal,free):
            self.assertEqual(a["choice"],b["choice"])
            self.assertEqual(a["prior"],b["prior"])
            if a["night"]!=b["night"]:
                self.assertNotEqual(a["after"],b["after"])
                break
        else:
            self.fail("no distinguishing intervention")

    def test_reconstruct_and_precommit(self):
        d=inspect(63007,"partial","active")
        k=lab.setup(63007)[2]
        weights=k.belief
        for row in d["history"]:
            w=drift(weights)
            self.assertEqual(leading(w),row["prior"])
            plain,actual=k.choose(w,row["x"])
            self.assertEqual(probe(plain,actual),row["probe"])
            self.assertEqual(row["plan"],actual.order)
            self.assertEqual(row["end"],actual.end)
            self.assertAlmostEqual(sum(w),1)
            for beta,action in ((0,plain),(BONUS,actual)):
                choices=[(risk-info*beta,c,mask) for (risk,info),(mask,c,p) in zip(row["forecast"],k.routes)]
                self.assertEqual(min(choices)[2],action.mask)
            weights=posterior(w,row["end"],row["night"][1]>k.cut)
            self.assertEqual(leading(weights),row["after"])

    def test_without_bonus(self):
        env=lab.setup(42)
        self.assertEqual(lab.branch(env,"free","active",True,beta=0),
                         lab.branch(env,"free","greedy",True))
        self.assertEqual(lab.branch(env,"free","greedy")[1][-1]["after"][0],"**0**")

    def test_active_contrast(self):
        a=lab.presentation(42,"normal","active")
        b=lab.presentation(42,"free","active")
        self.assertEqual(a["history"][:99],b["history"][:99])
        self.assertEqual(a["history"][99]["choice"],b["history"][99]["choice"])
        self.assertEqual(b["history"][99]["night"],[83,64])
        self.assertEqual(a["history"][99]["night"],[35,32])
        self.assertEqual(a["metrics"]["held_safe"],32)
        self.assertEqual(b["metrics"]["held_moves"],0)
        self.assertEqual(b["metrics"]["test_day"],100)

    def test_specific_partial_intervention(self):
        d=lab.presentation(63007,"partial","active")
        r=d["history"][122]
        self.assertEqual(r["plain"]["order"],(3,0))
        self.assertEqual(r["plan"],(3,))
        for v in (r["x"],r["plain"]["end"]):
            self.assertEqual(matches(d["initial"],v),matches(d["metrics"]["law"],v))
        self.assertTrue(r["diagnostic"])
        self.assertEqual(r["after"][0],"*****")
        self.assertEqual(d["history"][123]["after"][0],"**1**")
        self.assertTrue(audit06.check(63007)["only_designed"])

    def test_validation(self):
        for args in [(42,"partial","active"),(True,"normal","legacy"),
                     (0,"free","other"),(8,{},"forced"),(1,"normal",[])]:
            with self.assertRaises(ValueError):
                lab.presentation(*args)

    def test_exports(self):
        g=json.loads((lab.OUT/"doubt-42.json").read_text())
        self.assertEqual(g,json.loads(json.dumps(lab.presentation(42,"free","active"))))
        a=json.loads((lab.OUT/"experiment-06.json").read_text())
        values=[r for n in range(62000,62060) for r in lab.experiment(n)]
        self.assertEqual(lab.summary(values),a)
        with (lab.OUT/"experiment-06.csv").open(encoding="utf-8-sig",newline="") as stream:
            self.assertEqual(list(csv.DictReader(stream,delimiter=";")),
                [{k:str(v) if v is not None else "" for k,v in row.items()} for row in values])
        b=json.loads((lab.OUT/"audit-06.json").read_text())
        actual=[audit06.check(n) for n in range(63000,63090) if n%3!=0]
        self.assertEqual(actual,b["rows"])
        self.assertEqual(audit06.summarize(actual),b["total"])
