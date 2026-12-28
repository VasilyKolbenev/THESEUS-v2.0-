import csv
import json
import unittest
from dataclasses import replace
from nous import experiment07 as exp
from nous import audit07 as extra
from nous import transfer07
from nous.foresight import select,recall_risk


class FutureTests(unittest.TestCase):
    def test_two_forecasts_from_equal_evidence(self):
        k=exp.setup(42)[2]
        topics=[c.topic for c in exp.make_cases(42)]
        _,logs=exp.profiles(42)
        views,plans=exp.predict(k,topics,logs,exp.random_plan(42))
        reverse=exp.predict(k,topics,logs[::-1],exp.random_plan(42))
        self.assertEqual(reverse[0],views)
        self.assertEqual(reverse[1],plans[::-1])
        for i in [0,1]:
            f,p=plans[i]
            self.assertEqual(f["own"],plans[1-i][0]["swapped"])
            self.assertEqual(p["own"],plans[1-i][1]["swapped"])
            for name in p:
                self.assertLessEqual(sum(op!="none" for op in p[name]),2)
        self.assertNotEqual(plans[0][1]["own"],plans[1][1]["own"])
        self.assertAlmostEqual(recall_risk([False]*48),.02)

    def test_predictions_independent_of_answers(self):
        w,_,k,_,_,_=exp.setup(42)
        problems=exp.make_cases(42)
        rates,logs=exp.profiles(42)
        def plan(cases):
            return exp.predict(k,tuple(c.topic for c in cases),logs,exp.random_plan(42))
        before=plan(problems)
        changed=tuple(replace(c,rule=c.rule.translate(str.maketrans("01","10"))) for c in problems)
        self.assertEqual(before,plan(changed))
        new=exp.evaluate_cases(42,w,k,changed,before[0],rates)
        original=exp.evaluate_cases(42,w,k,problems,before[0],rates)
        self.assertNotEqual(new,original)
        self.assertEqual(before,plan(problems))

    def test_future_actions_replayed(self):
        sample=exp.simulate(42,True)
        for t in sample["topics"]:
            held=set(t["inputs"])
            seen={x for x,c in t["examples"]}
            self.assertFalse(held & seen)
            self.assertNotIn(t["question"],held|seen)
            for i,f in enumerate(t["possibilities"]):
                self.assertEqual(f["current"],t["current"][i]["mask"])
                self.assertEqual(f["blank"],t["lost"][i]["mask"])
                for key in ("current","lost","studied"):
                    r=t[key][i]
                    self.assertEqual(r["missed"],not exp.matches(t["law"],t["inputs"][i]^r["mask"]))
        self.assertEqual(sample["metrics"][0]["idle_errors"],15)
        self.assertEqual(sample["metrics"][0]["own_errors"],0)
        self.assertEqual(sample["metrics"][1]["own_errors"],3)

    def test_copy_and_practice_are_different(self):
        self.assertEqual(exp.version("note",True),"current")
        self.assertEqual(exp.version("lesson",True),"lost")
        self.assertEqual(exp.version("lesson",False),"studied")
        self.assertEqual(exp.version("none",False),"current")
        self.assertEqual(exp.version("none",True),"lost")
        self.assertEqual(select([dict(lesson_gain=-1,note_gain=0)]*3),("none",)*3)
        self.assertRaises(ValueError,select,[],budget=2)

    def test_novel_questions_and_no_feedback_within_exam(self):
        d=extra.test(65066,True)
        self.assertEqual(d["metrics"]["fixed_errors"],15)
        self.assertEqual(d["metrics"]["lookahead_errors"],0)
        for name,plan in d["plans"].items():
            self.assertLessEqual(len(plan),2)
            for i,t in enumerate(d["topics"]):
                banned=set(t["inputs"])|{x for x,c in t["examples"]}
                self.assertFalse({r["q"] for r in t["menu"]}&banned)
                if i not in plan:
                    self.assertEqual(t["results"][name],t["results"]["fixed"])
                else:
                    self.assertNotIn(plan[i],banned)
        self.assertEqual(extra.test(65005)["lookahead_harm"],1)

    def test_both_series_and_detailed_audit_reproduced(self):
        data=[r for i in range(64000,64080) for r in exp.simulate(i)]
        stats=exp.summarize(data)
        self.assertEqual(stats,json.loads((exp.OUT/"experiment-07.json").read_text()))
        self.assertEqual(stats["policies"]["idle"]["errors"]-stats["policies"]["own"]["errors"],
                         stats["prevented"]-stats["introduced"])
        self.assertEqual(json.loads(json.dumps(exp.simulate(42,True))),
                         json.loads((exp.OUT/"future-42.json").read_text()))
        rows=[]
        totals={m:{} for m in extra.METHODS}
        for seed in range(65000,65080):
            d=extra.test(seed,True)
            rows.append(d["metrics"])
            for m,vals in transfer07.measure(d).items():
                for k,v in vals.items():
                    totals[m][k]=totals[m].get(k,0)+v
        self.assertEqual(totals,json.loads((exp.OUT/"transfer-07.json").read_text()))
        self.assertEqual(extra.summarize(rows),json.loads((exp.OUT/"audit-07.json").read_text()))
        for stem,items in (("experiment-07",data),("audit-07",rows)):
            with (exp.OUT/(stem+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                self.assertEqual(list(csv.DictReader(stream,delimiter=";")),
                                 [{k:str(v) for k,v in r.items()} for r in items])

    def test_invalid_inputs(self):
        for seed in (None,False,1.5,-1,1000000,"1"):
            with self.assertRaises(ValueError):
                exp.simulate(seed)
