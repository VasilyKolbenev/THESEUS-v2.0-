import csv
import json
import unittest
from concurrent.futures import ProcessPoolExecutor
from nous import experiment09 as ex, audit09 as au
from nous.core2 import Nous2


class Nous2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=ex.demo()

    def test_exact_replay_after_gap(self):
        self.assertEqual(au.continuity(),dict(boundaries=408,resumed=184,same=True))
        self.assertEqual(json.loads(json.dumps(self.g)),json.loads((ex.OUT/"nous2-42.json").read_text()))
        a=Nous2.restore(au.POINT.read_text())
        b=Nous2.restore(a.save())
        self.assertEqual(b.save(),a.save())
        a.journal[0]["setting"]=-1
        self.assertNotEqual(b.journal[0]["setting"],-1)

    def test_blind_period(self):
        d=self.g
        self.assertEqual(len(d["log"]),408)
        for k,r in enumerate(d["log"]):
            self.assertEqual(set(r),{"sites","setting","enabled","observations","turn","outcomes","gauges"})
            self.assertEqual(len(r["observations"]),6)
            self.assertLessEqual(r["turn"]["cost"],22)
            if 224<=k<248:
                self.assertIsNone(r["outcomes"])
                self.assertIsNone(r["gauges"])
                self.assertEqual(d["rows"][k]["observed"],192)
        # Permuting the withheld outcomes must not change anything the agent chooses.
        original=ex.world(42)
        alternative=original[-1].copy()
        for i in range(224,248):
            rec=list(alternative[i])
            rec[7]=[[.999999 if failed else 0.]*3 for failed in d["rows"][i]["outcomes"]]
            alternative[i]=tuple(rec)
        from unittest.mock import patch
        with patch.object(ex,"world",return_value=(*original[:-1],alternative)):
            alt=ex.demo()
        self.assertEqual(alt["log"],d["log"])
        for i in range(224,248):
            self.assertEqual(alt["rows"][i]["outcomes"],[1-y for y in d["rows"][i]["outcomes"]])

    def test_no_cue_oracle(self):
        for law in ("body","site"):
            self.assertEqual(self.g["log"][:96],ex.demo(42,law)["log"][:96])
        for r in self.g["log"][:32]:
            self.assertTrue(all(c==a for c,a,y in r["observations"]))
        self.assertFalse(any(r["links"] for r in ex.demo(42,"stream","passive")["rows"]))
        for r in self.g["log"][312:344]:
            self.assertTrue(all(y[1]==y[2] for c,a,y in r["observations"]))
        self.assertEqual([self.g["rows"][d-1]["links"] for d in (225,226,227,251,282,314)],
                         [[0],[],[2],[],[1],[1,2]])

    def test_purpose_and_budget(self):
        for r in self.g["rows"][32:]:
            self.assertTrue(r["prepared"])
            self.assertIn(r["choice"],("wait","move","note"))
            price={"wait":0,"move":4,"note":16}
            self.assertEqual(r["action"]["cost"],r["probes"]+price[r["choice"]])
            self.assertAlmostEqual(sum(r["weights"]),1)
        self.assertEqual(self.g["rows"][226]["action"]["port"],2)
        self.assertEqual(self.g["rows"][226]["choice"],"note")
        self.assertEqual(self.g["rows"][226]["objective"],"*00*")

    def test_validate(self):
        for seed in (-2,1.1,True,1000000,[],None):
            with self.assertRaises(ValueError): ex.demo(seed)
        for law,policy in (("bad","active"),("body","oops"),([],None)):
            with self.assertRaises(ValueError): ex.demo(42,law,policy)
        x=json.loads(au.POINT.read_text())
        x["days"][0]["observations"][0][1][0]*=-1
        with self.assertRaises(ValueError): Nous2.restore(json.dumps(x))

    def test_replication(self):
        def read(name):
            return json.loads((ex.OUT/(name+".json")).read_text())
        def check(name,data):
            with (ex.OUT/(name+".csv")).open("r",encoding="utf-8-sig",newline="") as src:
                self.assertEqual(list(csv.DictReader(src,delimiter=";")),
                                 [{k:str(r[k]) if r.get(k) is not None else "" for k in data[0]} for r in data])
        with ProcessPoolExecutor(max_workers=4) as pool:
            data=[r for g in pool.map(ex.cohort,range(68000,68060)) for r in g]
            timing=list(pool.map(au.pair,range(69000,69060)))
        self.assertEqual(ex.summarize(data),read("experiment-09"))
        check("experiment-09",data)
        second=au.summarize(timing)
        second["continuity"]=au.continuity()
        self.assertEqual(second,read("audit-09"))
        check("audit-09",timing)
