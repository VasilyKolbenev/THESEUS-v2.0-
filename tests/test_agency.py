import unittest
from dataclasses import replace
from nous import agency as a, trial as t
from nous.mind import Mind, decide, forecast, observe, HYPOTHESES
from nous.experiment02 import batch


class AgencyTests(unittest.TestCase):
    def test_detector_has_hysteresis_and_rejects_one_surprise(self):
        d = a.Detector()
        controlled, external, unsure = (.5,.41,.09), (.06,.04,.90), (.2,.3,.5)
        self.assertIsNone(d.update(controlled))
        self.assertEqual(d.update(controlled),"linked")
        for b in (external,unsure,external):
            self.assertIsNone(d.update(b))
        self.assertEqual(d.status,"linked")
        self.assertEqual(d.update(external),"lost")
        self.assertIsNone(d.update(controlled))
        self.assertEqual(d.update(controlled),"linked")

    def test_active_clock_invariance_and_original_predictions(self):
        self.assertEqual(HYPOTHESES,("direct","mirror","auto"))
        for belief in ((1.,0.,0.),(.45,.5,.05),(.10,.1,.8)):
            m=Mind("test",steps=7,beliefs=belief)
            for cue in (1,-1):
                self.assertEqual(a.choose(m,cue,"active"),a.choose(replace(m,steps=8),cue,"active"))
                self.assertEqual(a.choose(m,cue,"original")["command"],decide(m,cue)["command"])
                for p in a.POLICIES:
                    action=a.choose(m,cue,p)
                    self.assertEqual(action["left"],forecast(m,cue,-1))
                    self.assertEqual(action["right"],forecast(m,cue,1))

    def test_replay_invariant_to_actions(self):
        tape=t.make_tape(42)
        for i in range(t.SIZE):
            self.assertEqual(t.move(tape,i,"R",1), t.move(tape,i,"R",-1))
            self.assertEqual(t.move(tape,i,"D",tape.cues[i]),tape.recorded[i])
            self.assertNotEqual(t.move(tape,i,"M",1),t.move(tape,i,"M",-1))

    def test_noise_free_exact_onset_and_recovery(self):
        tape=t.make_tape(42,0)
        control,replay,mirror=[t.run(tape,"active",mode) for mode in t.MODES]
        result=t.score(tape,"active",control,replay,mirror)
        self.assertTrue(result["ready"])
        self.assertIsNotNone(result["probe"])
        self.assertGreaterEqual(result["loss"],result["probe"])
        self.assertIsNotNone(result["recovery"])
        self.assertFalse(result["false_mirror"])
        p=t.run(tape,"passive","steady")
        self.assertEqual(p,t.run(tape,"passive","replay"))
        # Deliberately corrupt one prediction to verify leak detection.
        replay[1]["left"]=0
        with self.assertRaises(AssertionError):
            t.paired_check(tape,"active",control,replay)

    def test_manual_changes_recompute_only_future(self):
        schedule="D"*(t.SIZE-t.WARMUP)
        changed=schedule[:15]+"R"*50+"M"*71
        p=t.presentation(51,"original","manual",changed)
        self.assertEqual(p["history"][:39],t.presentation(51,"original","steady")["history"][:39])
        self.assertEqual(p["history"][39]["source"],"R")
        self.assertEqual(p["history"][89]["source"],"M")
        for invalid in ("", "R"*160, "!"*136, [], None):
            with self.assertRaises(ValueError):
                t.presentation(51,"active","manual",invalid)
        for invalid in (-1,9999999,True,0.3):
            with self.assertRaises(ValueError):
                t.make_tape(invalid)

    def test_independent_observer_can_reconstruct_history(self):
        for policy in a.POLICIES:
            m=Mind("blind")
            for r in t.run(t.make_tape(52),policy,"replay"):
                d=a.choose(m,r["cue"],policy if m.steps>=t.WARMUP else "original")
                self.assertEqual(r["command"],d["command"])
                m=observe(m,r["cue"],d["command"],r["outcome"],d["probing"])
                self.assertEqual(m.beliefs,(r["direct"],r["mirror"],r["external"]))

    def test_reproducibility(self):
        stats,rows=batch(901,3,.1)
        self.assertEqual((stats,rows),batch(901,3,.1))
        self.assertEqual(len(rows),9)
        self.assertEqual(stats["strategies"]["passive"]["probe"]["n"],0)
