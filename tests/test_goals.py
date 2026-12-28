import json
import unittest
from copy import deepcopy
from dataclasses import replace
from nous import experiment05 as lab
from nous import audit05
from nous.intention import deficit, matches, vocabulary, Mind, infer


class GoalTests(unittest.TestCase):
    def setUp(self):
        self.w=lab.room(42)
        self.days=lab.weather(42)
        self.motor=lab.Navigator(self.w.layout,lab.calibration()[0])

    def test_blind_before_outcome(self):
        # The opposing law cannot affect commands or working memory before the night.
        mind,_=lab.train(self.w,self.days)
        saved=deepcopy(mind)
        alt=replace(self.w,pattern=audit05.flipped(self.w.pattern))
        left,right=[lab.experience(w,mind,self.motor,w.pads,4,self.days[2]) for w in (self.w,alt)]
        for field in ("goal","steps","cost","reason","evening"):
            self.assertEqual(left[field],right[field])
        self.assertNotEqual(left["protected"],right["protected"])
        self.assertEqual(mind,saved)
        self.assertIsNone(Mind(5).goal)

    def test_recovers_state_from_blind_sensors(self):
        # Reconstruct using buttons, readings and gauges alone. Never provide the key.
        for seed in (42,60002,60014):
            g=lab.simulate(seed,True)
            for history in ("history","sham"):
                m=Mind(5)
                for day in g[history]:
                    self.assertEqual(lab.visible(m.goal),day["goal"])
                    x=day["start"]
                    for _,observed,_,key in day["steps"]:
                        if key is not None:
                            m.observe(key,x,observed)
                        x=observed
                    m.remember(x,*day["night"])
                    self.assertEqual(lab.visible(m.goal),day["commitment"])

    def test_sufficiency_and_screening(self):
        self.assertEqual(len(vocabulary(5)),242)
        self.assertIsNone(infer(5,{v:0 for v in range(32)}))
        self.assertIsNone(infer(5,{v:v%2 for v in range(10)}))
        for text in ("***1*","0*1**","1*0*1"):
            obs={v:float(not matches(text,v)) for v in range(32)}
            self.assertEqual(infer(5,obs).text,text)
        self.assertIsNone(infer(5,{v:float((v&1)^((v>>1)&1)) for v in range(32)}))

    def test_motor_budget_and_frozen_forks(self):
        for seed in (42,60001,60002,61014):
            w=lab.room(seed)
            contexts=lab.weather(seed)
            m,h=lab.train(w,contexts)
            snapshot=deepcopy(m)
            self.assertFalse(set(w.pads)&set(w.moved))
            tt=lab.trials(w,m,contexts)
            self.assertEqual(snapshot,m)
            for x,(a,b,c) in enumerate(zip(tt["live"],tt["off"],tt["broken"])):
                self.assertEqual(a["steps"],c["steps"])
                self.assertEqual(a["weather"],b["weather"])
                self.assertEqual(b["start"],x)
                self.assertFalse(b["steps"])
                self.assertEqual(tuple(a["night"]),lab.night(100-a["cost"],a["protected"],*a["weather"]))
                self.assertLessEqual(len(a["steps"]),lab.DAY)
                at,e=w.origin,100
                for cell,reading,energy,key in a["steps"]:
                    if key is None:
                        self.assertIn(cell,w.layout.neighbors[at])
                        e-=1
                    else:
                        self.assertEqual(cell,w.moved[key])
                        self.assertEqual(at,cell)
                        e-=lab.PRICE
                    at=cell
                    self.assertEqual(e,energy)
                self.assertEqual(a["cost"],100-e)

    def test_evidence_has_delay(self):
        g=lab.simulate(42,True)
        self.assertFalse(any(d["goal"] for d in g["history"][:20]))
        self.assertEqual(g["history"][20]["goal"]["text"],"**0**")
        self.assertEqual(g["history"][20]["cost"],13)
        self.assertEqual(g["history"][20]["night"],[67,68])
        self.assertLess(deficit(100,100),deficit(87,100))
        self.assertEqual(lab.night(87,True,4,0,0),(87,100))
        self.assertAlmostEqual(lab.night(87,True,4,0)[0],67)
        self.assertTrue(g["metrics"]["passed"])

    def test_sham_and_identical_experience(self):
        original=lab.simulate(60014)
        self.assertTrue(original["sham_ever"])
        self.assertFalse(original["sham_end"])
        g=audit05.evaluate(61000,True)
        self.assertEqual(g["history"]["normal"],g["history"]["free"])
        self.assertLess(g["metrics"]["skip_spent"],g["metrics"]["free_spent"])

    def test_replay_export_and_inputs(self):
        sample=json.loads((lab.OUT/"goals-42.json").read_text())
        self.assertEqual(json.loads(json.dumps(lab.simulate(42,True))),sample)
        for seed in (-1,10**6,False,4.2,"42"):
            with self.assertRaises(ValueError):
                lab.simulate(seed)

    def test_report_summaries(self):
        main=json.loads((lab.OUT/"experiment-05.json").read_text())
        self.assertEqual(lab.summary(main["worlds"]),main["total"])
        self.assertEqual(main["worlds"],[lab.simulate(n) for n in range(60000,60060)])
        extra=json.loads((lab.OUT/"audit-05.json").read_text())
        self.assertEqual(audit05.summarize(extra["worlds"]),extra["total"])
        self.assertEqual(extra["worlds"],[audit05.evaluate(n) for n in range(61000,61060)])
