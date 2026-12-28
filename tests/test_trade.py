import csv
import json
from concurrent.futures import ProcessPoolExecutor
from random import Random
import unittest

from nous import experiment16 as ex,audit16 as audit
from nous.trade import Trader,donation,ChoiceRule,distribution


def read(name):
    return json.loads((ex.OUT/(name+".json")).read_text(encoding="utf-8"))


class TestTrade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.minds=ex.residents(42)

    def test_income_and_observation(self):
        for x in (0,1):
            self.assertEqual(ex.payment(x,0,x),(3,2))
            self.assertEqual(ex.payment(x,1,1-x),(-3,2))
            self.assertEqual(ex.payment(x,1,x),(3,-1))
            self.assertEqual(ex.payment(x,0,1-x),(-3,-1))
            self.assertEqual(ex.payment(x,1,None),(0,0))
        a=Trader(self.minds[2])
        self.assertEqual(a.wallet,0)
        q=a.values[:]
        for _ in range(10):
            a.cover(.5)
        self.assertEqual(a.wallet,-a.paid)
        self.assertEqual(a.values,q)
        self.assertGreater(a.paid,0)
        self.assertEqual(distribution([0,0,0,0,0],(1,4)),[0,.5,0,0,.5])
        self.assertEqual(donation(ChoiceRule()),.25)

    def test_routing(self):
        for seed in range(100):
            ports=ex.wiring(seed)
            for i in ex.IDS:
                self.assertEqual(sorted(ports[i]),list(ex.PEERS[i]))
                for j in ex.PEERS[i]:
                    self.assertEqual(set(ex.THIRD[i,j]),set(ex.IDS)-{i,j})
                    self.assertEqual(ex.risk(ports,i,j,False)+ex.risk(ports,i,j,True),10)
                self.assertEqual(sorted(ex.risk(ports,j,i,True) for j in ex.PEERS[i]),[1,5,9])

    def test_archive_and_example(self):
        for bad in (True,False,-1,1000000,1.0,None,"42"):
            with self.assertRaises(ValueError):
                ex.simulate(bad)
        d=ex.simulate(42,True)
        self.assertEqual(json.loads(json.dumps(d)),read("trust-42"))
        c=d["count"]
        self.assertEqual(c["pass"]+c["deals"],ex.PHASE*2)
        self.assertEqual(c["losses"]+c["correct"]+c["silent"],c["deals"])
        self.assertEqual(sum(r["paid"] for r in d["history"][-1]["gifts"]),c["aid"])
        self.assertEqual(c["aid"],sum(r["rescued"] for r in d["history"][-1]["gifts"]))
        for i,k in enumerate(ex.TYPES):
            saved=read("trade-42-"+k)
            a=Trader.restore(json.dumps(saved))
            self.assertEqual(json.loads(a.snapshot()),saved)
            self.assertEqual(a.mind.store_social(),self.minds[i].store_social())
            self.assertEqual(a.wallet,d["history"][-1]["gifts"][i]["balance"])
        with self.assertRaises(ValueError):
            Trader.restore(self.minds[0].store_social())

    def test_cues_and_compatibility(self):
        room=ex.Market(42,self.minds)
        a,b=room.people[:2]
        self.assertTrue(ex.reliable(a,b))
        self.assertEqual(ex.paired(room.people)[0]["switch"],0)
        a.read=[0,0]
        self.assertFalse(ex.reliable(a,b))
        s,_=ex.paired(room.people)
        self.assertEqual(s["coverage"],.75)
        for t in room.people:
            t.read=[1,1]
        s,_=ex.paired(room.people)
        self.assertIsNone(s["switch"])
        self.assertEqual(s["all_switch"],0)

    def test_no_return_channel(self):
        x=ex.Market(42,self.minds)
        y=ex.Market(42,self.minds)
        for a in y.people:
            a.gift=ChoiceRule([20,0,-20,0,0,0])
        for t in range(1000):
            x.step()
            y.step()
        self.assertEqual(audit.signature(x),audit.signature(y))
        self.assertNotEqual(x.count["aid"],y.count["aid"])
        self.assertEqual(x.count["net"]-y.count["net"],2*(x.count["aid"]-y.count["aid"]))

    def test_instant_switch(self):
        h=read("trust-42")["history"]
        a,b=[r for r in h if r["t"]==ex.PHASE]
        self.assertEqual(a["gifts"],b["gifts"])
        self.assertEqual(a["probes"],b["probes"])
        self.assertEqual(a["trust"]["gap"],-b["trust"]["gap"])
        for x,y in zip(a["clients"],b["clients"]):
            self.assertEqual(x["q"],list(reversed(y["q"])))

    def test_series(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            for mod,fn,name in ((ex,ex.simulate,"experiment-16"),(audit,audit.trial,"audit-16")):
                rows=list(pool.map(fn,range(mod.FIRST,mod.FIRST+mod.GROUPS)))
                self.assertEqual(mod.summary(rows),read(name))
                with (ex.OUT/(name+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                    saved=list(csv.DictReader(stream,delimiter=";"))
                self.assertEqual(saved,[{k:("" if v is None else str(v)) for k,v in row.items()}
                                        for row in rows])
