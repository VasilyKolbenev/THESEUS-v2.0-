import csv
import json
import unittest
from nous import experiment08 as lab
from nous import audit08 as audit
from nous.individual import Memory,compressed


class IndividualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=lab.characterize(42,True)

    def test_gallery_and_exam_disjoint(self):
        d=self.d
        blocked=set(d["exam"])|set(d["gallery"])
        self.assertEqual(len(blocked),128)
        self.assertFalse(any(tuple(z[1:4]) in blocked for rows in d["logs"] for z in rows))
        self.assertTrue(all(j!=k and d["matches"][k]==j for j,k in enumerate(d["matches"])))

    def test_reconstruct_from_exposures(self):
        d=self.d
        for i,log in enumerate(d["logs"]):
            s=Memory()
            self.assertEqual(s,Memory())
            for slot,c,b,a,key,need,failed in log:
                self.assertEqual(s.action(slot,(c,b,a)),key)
                s.update(slot,need,failed)
            self.assertEqual(compressed(s.episodes),tuple(s.beliefs))
            self.assertEqual(lab.answer(s,d["exam"]),d["stages"][0]["actions"][i])
            self.assertEqual(lab.answer(s,d["gallery"]),d["known"][i])
            prior=s.beliefs.copy()
            s.episodes.clear()
            self.assertEqual(lab.answer(s,d["exam"]),d["stages"][0]["actions"][i])
            self.assertEqual(prior,s.beliefs)

    def test_mixed_example(self):
        d=self.d
        a,b=d["stages"][0]["actions"][0],d["stages"][0]["actions"][9]
        self.assertEqual((a[266],b[266],d["mixed"]["0-9"][266]),(2,1,3))
        self.assertEqual(lab.crossing(a,b,d["mixed"]["0-9"])["third"],6)
        for i,j in [(0,9),(3,7),(8,1)]:
            people=[Memory.from_episodes([(e[0],e[5],e[6]) for e in d["logs"][k]]) for k in (i,j)]
            left,right=people
            self.assertEqual(lab.answer(left.transfer(right,"world"),d["exam"]),d["mixed"][f"{j}-{i}"])
            self.assertEqual(lab.answer(right.transfer(left,"both"),d["exam"]),d["stages"][0]["actions"][i])
            duplicate=left.transfer(right,"both")
            n=right.counts[0][0]
            duplicate.update(0,False,True)
            self.assertEqual(right.counts[0][0],n)

    def test_constant_stream_and_ties(self):
        d=self.d
        same=[lab.signature(d["virgin"])]*10
        self.assertEqual(lab.recognize(same,d["known"][3]),(.1,)*10)
        self.assertEqual(d["stats"]["initial"],.1)
        self.assertEqual(d["stats"]["tied"],.1)
        for frame in d["stages"]:
            for i,j in [(0,1),(3,5),(9,2)]:
                for s in range(8):
                    start=d["stages"][0]["estimates"]
                    now=frame["estimates"]
                    for col in (0,1):
                        self.assertAlmostEqual(now[i][s][col]-now[j][s][col],
                          (start[i][s][col]-start[j][s][col])*34/(34+frame["t"]//8))

    def test_no_hidden_choice(self):
        a,b=Memory(),Memory()
        prices=(13,15,4)
        for i in range(256):
            for m in (a,b):
                self.assertIsInstance(m.action(i%8,prices),int)
                m.update(i%8,bool(i%3),bool(i%5))
        self.assertEqual(a,b)
        events=[(prices,True,False)]*8
        m1,_=audit.run(a,events,"full")
        lab.live(b,events)
        self.assertEqual(m1.beliefs,b.beliefs)
        with self.assertRaises(ValueError):
            a.transfer(b,"unknown")
        for seed in (-1,10**6,True,None,"42"):
            with self.assertRaises(ValueError):
                lab.characterize(seed,True)

    def test_complete_reproduction(self):
        def read(name):
            return json.loads((lab.OUT/(name+".json")).read_text())
        def check_csv(name,items):
            with (lab.OUT/(name+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                self.assertEqual(list(csv.DictReader(stream,delimiter=";")),
                                 [{k:str(v) for k,v in row.items()} for row in items])
        self.assertEqual(json.loads(json.dumps(self.d)),read("identity-42"))
        data=[lab.characterize(i) for i in range(66000,66040)]
        self.assertEqual(lab.summarize(data),read("experiment-08"))
        check_csv("experiment-08",[r["stats"] for r in data])
        check_csv("transfers-08",[t for r in data for t in r["transfer"]])
        rows=[audit.check(i) for i in range(67000,67040)]
        stats=audit.summarize(rows)
        stats["numeric"]=audit.numeric()
        self.assertEqual(stats,read("audit-08"))
        check_csv("audit-08",rows)
