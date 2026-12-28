import csv
import json
import unittest

from nous import atlas as a,atlas_study as s


class TestAtlas(unittest.TestCase):
    def test_assets_and_projection(self):
        from nous.atlas_data import project,unproject
        self.assertEqual(len(a.CITIES),1100)
        self.assertEqual([a.CITIES[i]['name'] for i in a.HOME],
                         ['Москва','Архангельск','Екатеринбург','Волгоград'])
        for i,c in enumerate(a.CITIES):
            self.assertEqual(i,c["id"])
            self.assertGreater(c["pop"],0)
            for x,y in zip(unproject(c["x"],c["y"]),(c["lon"],c["lat"])):
                self.assertAlmostEqual(x,y,delta=.005)
        for homes in (a.HOME,(3,8,2,11),(0,1,2,25)):
            graph=a.network(homes)
            self.assertEqual(len(graph),12)
            for (i,j),link in graph.items():
                self.assertEqual(link["km"],graph[j,i]["km"])
                self.assertNotIn(link["via"],homes)
                self.assertGreaterEqual(link["detour"]+1,link["km"])

    def test_input(self):
        for seed in [True,None,-1,1e3,1000000]:
            with self.assertRaises(ValueError):
                a.simulate(seed)
        for homes in [None,[1,1,1,1],[0,1,2,True],[0,1,2,1100],[]]:
            with self.assertRaises(ValueError):
                a.simulate(homes=homes)
        for cut in [{},dict(agent=4,day=1,kind="dark"),dict(agent=0,day=121,kind="crop"),
                    dict(agent=3,day=False,kind="reset"),dict(agent=1,day=1,kind="bad")]:
            with self.assertRaises(ValueError):
                a.simulate(cut=cut)

    def test_reference(self):
        for key in ('open','block','dark'):
            saved=json.loads((a.OUT/f"atlas-42-{key}.json").read_bytes())
            self.assertEqual(saved,a.simulate(cut=saved["cut"]))

    def test_balance(self):
        for kind in a.CUTS:
            g=a.simulate(84003,(54,1,2,25),dict(agent=2,day=11,kind=kind))
            base=a.simulate(84003,(54,1,2,25))
            self.assertEqual(g["days"][:10],base["days"][:10])
            self.assertNotEqual(g["days"][10:],base["days"][10:])
            for r,b in zip(g["days"],base["days"]):
                t=r["totals"]
                self.assertEqual(t["sent"],t["delivered"]+t["lost"]+3*len(r["cargo"]))
                for i,x in enumerate(r["moves"]):
                    self.assertAlmostEqual(sum(x["chance"]),1,places=5)
                    self.assertEqual(x["draw"],b["moves"][i]["draw"])
                    self.assertGreater(x["chance"][x["choice"]],0)
                    self.assertNotEqual(x["i"],x["peer"])
                    self.assertIsNone(x["seen"][i])
                    self.assertGreaterEqual(x["end"],0)
                    if kind=="crop" and i==2 and 11<=r["day"]<23:
                        self.assertEqual(x["income"],0)

    def test_routing(self):
        for kind in ("dark","block"):
            g=a.simulate(cut=dict(kind=kind,agent=2,day=31))
            for d in g["days"]:
                for box in d["cargo"]:
                    self.assertEqual(box["broken"],box["src"]==2 and box["day"]>=31 and not box["route"])
                for r in d["receipts"]:
                    self.assertEqual(r["seen"],not(kind=="dark" and r["src"]==2 and r["day"]>=31))

    def test_study(self):
        rows=[s.trial(i) for i in range(s.FIRST,s.FIRST+s.N)]
        self.assertEqual(s.summary(rows),json.loads((a.OUT/"atlas-study.json").read_bytes()))
        with (a.OUT/"atlas-study.csv").open(encoding="utf-8-sig",newline="") as stream:
            self.assertEqual(list(csv.DictReader(stream,delimiter=";")),
                             [{k:str(v) for k,v in row.items()} for row in rows])
