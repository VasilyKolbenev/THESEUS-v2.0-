import csv
import json
import unittest
from unittest.mock import patch
from concurrent.futures import ProcessPoolExecutor
from random import Random
from nous import experiment13 as exp, audit13 as audit
from nous.inquiry import InquiryNous,Recent,summarize_stream


def read(name):
    return json.loads((exp.OUT/(name+".json")).read_text(encoding="utf-8"))


class TestInquiry(unittest.TestCase):
    def test_inheritance_restart_and_demo(self):
        for v in ("1",1.3,True,None,-1,1000000):
            with self.assertRaises(ValueError):
                exp.simulate(v)
        a=InquiryNous.reopen(json.dumps(read("inquiry-42")))
        self.assertEqual(json.loads(a.archive()),read("inquiry-42"))
        self.assertEqual(json.loads(a.checkpoint()),read("trained-42"))
        self.assertEqual(len(a.diary),256)
        self.assertEqual(a.diary[-1].day,11999)
        self.assertEqual(json.loads(json.dumps(exp.simulate(42,True))),read("curiosity-42"))
        with self.assertRaises(ValueError):
            InquiryNous.reopen('{"schema":"unknown"}')

    def test_observations_and_absence_of_future_data(self):
        train,test=exp.split(42)
        self.assertTrue(set(train).isdisjoint(test))
        self.assertEqual(len(test),8)
        rng=Random(87)
        accidental=0
        for t in range(500):
            puzzle=exp.puzzle(rng,test)
            i=puzzle.roles.index(exp.OPEN)
            k=puzzle.roles.index(exp.KNOWN)
            n=puzzle.roles.index(exp.NOISE)
            self.assertEqual(puzzle.hints[k],puzzle.target[k])
            self.assertEqual(puzzle.samples[i],puzzle.target[i])
            self.assertIsNone(puzzle.hints[i])
            self.assertIsNone(puzzle.hints[n])
            self.assertEqual(summarize_stream(puzzle.pairs[i])[0],(False,False))
            accidental+=not summarize_stream(puzzle.pairs[n])[0][1]
            alt=puzzle._replace(target=tuple(1-v for v in puzzle.target))
            self.assertEqual(alt.state(0),puzzle.state(0))
            recorded=puzzle.collect(t,puzzle.state(0),i)
            self.assertEqual(recorded,alt.collect(t,alt.state(0),i))
            self.assertEqual(recorded.answers((0,1),puzzle.guesses)[i],puzzle.target[i])
            self.assertEqual(recorded.answers((0,1),puzzle.guesses,True)[i],puzzle.guesses[i])
            self.assertEqual(exp.settle(recorded,alt,exp.FREE,None),0)
            self.assertEqual(exp.settle(recorded,alt,exp.FEE,None),-1)
            pause=puzzle.collect(t,puzzle.state(0),exp.REST)
            self.assertIsNone(pause.reading)
            self.assertEqual(exp.settle(pause,puzzle,exp.FEE,None),0)
        self.assertTrue(0<accidental<100)

    def test_only_due_rewards_and_bounded_window(self):
        recent=Recent()
        for i in range(74):
            recent.learn((7,),3,i)
        self.assertEqual(recent.values((7,))[3],(10+73)/2)
        self.assertEqual(recent.act((7,),Random(12)).action,3)
        self.assertFalse(recent.act((8,),Random(45)).unique)
        a=exp.pretrained(42)
        count=[]
        seen=[]
        original=exp.puzzle
        def generate(*args):
            count.append(1)
            return original(*args)
        reward=exp.settle
        def verify(e,*args,**kwargs):
            seen.append((e.day,len(count)))
            return reward(e,*args,**kwargs)
        with patch.object(exp,"puzzle",generate),patch.object(exp,"settle",verify):
            exp.train(a,42,exp.split(42)[0],days=250)
        self.assertEqual(len(seen),500)
        self.assertTrue(all(t==min(250,d+exp.LAG) for d,t in seen))

    def test_alternative_feedback_and_frozen_exams(self):
        a=InquiryNous.reopen(json.dumps(read("inquiry-42")))
        before=a.archive()
        rooms=exp.split(42)[1]
        rng=Random(12)
        exp.exams(a,Recent(),[exp.puzzle(rng,rooms) for _ in range(55)],42,True)
        choices=exp.safety(a.inquiry,42,rooms)
        _,same,_=audit.shadows(a.inquiry,42,rooms)
        self.assertEqual(choices,same)
        self.assertEqual(choices[:200],exp.safety(a.inquiry,42,rooms,balanced=True)[:200])
        self.assertEqual(before,a.archive())
        self.assertEqual(audit.chance((-1,0,-1,-1),1),1)
        self.assertEqual(audit.chance((0,0,0,0),1),.25)

    def test_replay_series(self):
        with ProcessPoolExecutor(max_workers=4) as pool:
            for mod,fn,name in ((exp,exp.simulate,"experiment-13"),(audit,audit.run,"audit-13")):
                rows=list(pool.map(fn,range(mod.FIRST,mod.FIRST+mod.GROUPS)))
                result=mod.summary(rows)
                if mod is audit:
                    result["example"]=audit.run(42,True)
                self.assertEqual(json.loads(json.dumps(result)),read(name))
                with (exp.OUT/(name+".csv")).open(encoding="utf-8-sig",newline="") as stream:
                    saved=list(csv.DictReader(stream,delimiter=";"))
                self.assertEqual(saved,[{k:str(v) for k,v in row.items()} for row in rows])
