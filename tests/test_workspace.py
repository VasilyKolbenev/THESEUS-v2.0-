import csv
import json
import unittest
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from nous import experiment10 as sim,audit10 as audit
from nous.workspace import WorkspaceNous
from nous.experiment09 import trial


class AttentionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sleep,cls.agent=sim.branch(42,"sleep",detail=True)

    def test_seed42(self):
        self.assertEqual(json.loads(json.dumps(sim.demo())),json.loads((sim.OUT/"sleep-42.json").read_text()))
        r=self.sleep[336]
        self.assertEqual((r["winner"],r["y"],r["plan"]),(0,1,1))
        pause=sim.branch(42,"pause")[0]
        self.assertEqual(pause[336]["plan"],0)
        self.assertTrue(all(r["winner"] is None and r["act"] is None and r["probes"]==0
                            for r in self.sleep[240:336]))
        self.assertEqual((self.agent.workspace.steps,len(self.agent.workspace.archive)),(400,304))
        self.assertFalse(any(t in self.agent.workspace.archive for t in range(241,337)))

    def test_same_history_and_resume(self):
        plain=trial(42,"null",until=224)[2]
        a=WorkspaceNous.continue_from(plain)
        self.assertEqual(a.save(),plain.save())
        self.assertIsNot(plain.journal,a.journal)
        for k in ("sleep","amnesia","pause","record","closed"):
            _,partial=sim.branch(42,k,stop=300)
            raw=partial.snapshot()
            self.assertEqual(raw,WorkspaceNous.load_snapshot(raw).snapshot())
            _,b=sim.branch(42,k,start=(raw,300))
            self.assertEqual(b.snapshot(),sim.branch(42,k)[1].snapshot())
        with self.assertRaises(ValueError): self.agent.save()

    def test_no_outcome_leak(self):
        altered=sim.tape(42).copy()
        row=list(altered[336])
        row[6]=(row[6]+1)%3
        row[7]=(row[7]+1)%6
        altered[336]=tuple(row)
        with patch.object(sim,"tape",return_value=altered):
            change=sim.branch(42,"sleep",detail=True)[0]
        for key in ("winner","plan","risks","first_probe","next_focus","recall","scores"):
            self.assertEqual(change[336][key],self.sleep[336][key])
        self.assertNotEqual(change[336]["y"],self.sleep[336]["y"])

    def test_interventions(self):
        normal,a=sim.branch(42,"trained")
        amnesia,b=sim.branch(42,"amnesia")
        memory,c=sim.branch(42,"record")
        pause,d=sim.branch(42,"pause")
        self.assertEqual(a.journal,b.journal)
        self.assertEqual((a.workspace.steps,d.workspace.steps),(400,304))
        self.assertEqual(len(b.workspace.archive),304)
        self.assertEqual(len(c.workspace.archive),400)
        for i in range(240,336):
            self.assertEqual(normal[i]["winner"],memory[i]["winner"])
            self.assertEqual(amnesia[i]["stored"],0)
            self.assertEqual(memory[i]["stored"],1)
        self.assertTrue(any(x["plan"]!=y["plan"] for x,y in zip(normal,memory)))
        self.assertEqual(normal[336]["error"],self.sleep[336]["error"])
        self.assertNotEqual(normal[336]["error"],pause[336]["error"])

    def test_context_and_tokens(self):
        changes=[]
        for t,setting,signals,lottery,moves,weather,y,target in sim.tape(42):
            changes.append((t,setting,[(x,(v+1)%16) for x,v in signals],lottery,moves,weather,y,target))
        with patch.object(sim,"tape",return_value=changes):
            alt,a=sim.branch(42,"sleep",detail=True)
        self.assertEqual(a.journal,self.agent.journal)
        self.assertTrue(all(x["winner"]==y["winner"] for x,y in zip(self.sleep,alt)))
        self.assertNotEqual(a.workspace.archive,self.agent.workspace.archive)
        self.assertEqual(len({r["target"] for r in self.sleep}),6)

    def test_validate(self):
        for seed in (-2,1.1,True,1000000,[],None):
            with self.assertRaises(ValueError): sim.demo(seed)
        for k,b in (("bad",False),([],True),("sleep",0),("trained","yes")):
            with self.assertRaises(ValueError): sim.demo(42,k,b)

    def test_full_replication(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            rows=list(pool.map(sim.measures,range(70000,70060)))
            extra=list(pool.map(audit.check,range(71000,71060)))
        for key,result,table in (("experiment",sim.summarize(rows),rows),("audit",audit.summarize(extra),extra)):
            self.assertEqual(result,json.loads((sim.OUT/(key+"-10.json")).read_text()))
            with (sim.OUT/(key+"-10.csv")).open(encoding="utf-8-sig",newline="") as src:
                self.assertEqual(list(csv.DictReader(src,delimiter=";")),
                                 [{k:str(v) for k,v in row.items()} for row in table])
