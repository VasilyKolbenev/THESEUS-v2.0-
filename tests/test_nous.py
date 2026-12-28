from dataclasses import replace
from pathlib import Path
import math
import os
import subprocess
import sys
import tempfile
import unittest

from lab import Supervisor, ROOT
from nous import store
from nous.worker import Lab
from nous.mind import Mind, PRIOR, HYPOTHESES, decide, observe, forecast, self_report


class ModelTest(unittest.TestCase):
    def test_equal_prior_and_mirror(self):
        m=Mind('a')
        self.assertAlmostEqual(forecast(m,1,1),forecast(m,1,-1))
        m=replace(m,beliefs=(0.,1.,0.))
        self.assertLess(self_report(m)['influence'],0)
        self.assertGreater(forecast(m,1,-1),forecast(m,1,1))

    def test_no_information_when_two_explanations_agree(self):
        m=observe(Mind('a'),1,1,1,True)
        self.assertAlmostEqual(m.beliefs[0],m.beliefs[2])
        self.assertLess(m.beliefs[1],m.beliefs[2])
        self.assertAlmostEqual(sum(m.beliefs),1.)

    def test_no_hidden_mode_in_policy(self):
        m=Mind('a')
        self.assertEqual(decide(m,1),decide(replace(m,identity='another'),1))
        self.assertNotEqual(decide(replace(m,beliefs=(.99,.005,.005),steps=24),1)['command'],
                            decide(replace(m,beliefs=(.005,.99,.005),steps=24),1)['command'])

    def test_bad_snapshot(self):
        for value in ([0,0,0],[-.1,.1,1.],[math.nan,.2,.3],[.2,.8]):
            with self.assertRaises(ValueError):
                Mind.load(Mind("X").snapshot()|{"beliefs":value})


class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"test.sqlite"

    def lab(self):
        lab=Lab(self.path)
        self.addCleanup(lab.db.close)
        return lab

    def test_persistent_identity_and_world(self):
        a=self.lab()
        snap=a.act(dict(action='step',count=24,revision=0))
        changed=a.act(dict(action='mode',mode='auto',revision=1))
        self.assertEqual(snap['mind'],changed['mind'])
        a.db.close()
        b=self.lab()
        self.assertEqual(snap['mind'],b.state()['mind'])
        self.assertEqual(b.state()['world'],'auto')
        self.assertEqual(b.state()['next'],snap['next'])
        self.assertEqual(store.verify(b.db,b.state()['mind']['identity']).steps,24)

    def test_two_agents_and_old_tab(self):
        a=self.lab()
        first=a.act(dict(action='mode',mode='direct',revision=0))
        new=a.act(dict(action='new',revision=1))
        self.assertNotEqual(first['mind']['identity'],new['mind']['identity'])
        with self.assertRaises(ValueError):
            a.act(dict(action='step',count=1,revision=1))
        loaded=a.act(dict(action='select',identity=first['mind']['identity'],revision=2))
        self.assertEqual(first['mind'],loaded['mind'])
        self.assertEqual('direct',loaded['world'])

    def test_silent_switch(self):
        a=self.lab()
        old=a.act(dict(action='step',count=24,revision=0))
        self.assertEqual(old['model']['likely'],'mirror')
        a.act(dict(action='mode',mode='direct',revision=1))
        m=a.act(dict(action='step',count=24,revision=2))
        self.assertEqual(m['model']['likely'],'direct')
        self.assertEqual(len(a.act(dict(action='export'))['events']),48)

    def test_uncommitted_work_is_rolled_back_by_sqlite(self):
        a=self.lab()
        snap=a.act(dict(action='step',count=8,revision=0))
        a.db.close()
        # This child exits after writing a batch but before SQLite COMMIT.
        code=("import sys,os;from nous.worker import Lab;from nous import store;"
              "l=Lab(sys.argv[1]);l.db.execute('BEGIN IMMEDIATE');"
              "store.advance(l.db,l.initial,'mirror',42,8,l.boot);os._exit(37)")
        proc=subprocess.run([sys.executable,'-B','-c',code,str(self.path)],cwd=ROOT,
                            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        self.assertEqual(proc.returncode,37)
        recovered=self.lab()
        self.assertEqual(snap['mind'],recovered.state()['mind'])
        self.assertEqual(len(recovered.act(dict(action='export'))['events']),8)

    def test_event_history_detects_mismatch(self):
        a=self.lab()
        a.act(dict(action='step',count=8,revision=0))
        a.db.execute("DELETE FROM events WHERE n=3")
        with self.assertRaises(ValueError):
            a.act(dict(action='export'))

    def test_process_boundary(self):
        s=Supervisor(self.path)
        self.addCleanup(s.close)
        old=s.handle(dict(action='step',count=8,revision=0))
        new=s.handle(dict(action='restart',boot=old['boot'],revision=1))
        self.assertNotEqual(old['boot'],new['boot'])
        self.assertEqual(old['mind'],new['mind'])
        self.assertEqual(old['next'],new['next'])
        with self.assertRaises(ValueError):
            s.handle(dict(action='restart',boot=old['boot'],revision=1))


if __name__=='__main__':
    unittest.main()
