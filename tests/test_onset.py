import unittest
from nous.onset import infer, at_alarm
from nous.trial import make_tape,run


class OnsetTests(unittest.TestCase):
    def test_control_ties_and_disjoint_maxima(self):
        same=(1,1,1)
        direct=(1,-1,-1)
        replay=(1,-1,1)
        self.assertEqual(infer([same]*5),dict(spans=[[1,5]],no_change=True))
        self.assertEqual(infer([direct]*5),dict(spans=[],no_change=True))
        self.assertEqual(infer([replay,direct,replay]),dict(spans=[[1,1],[3,3]],no_change=False))

    def test_prefix_only(self):
        rows=run(make_tape(42),"active","replay")
        seen=[{k:r[k] for k in ("cue","command","outcome")} for r in rows[:64]]
        self.assertEqual(at_alarm(seen,64),dict(spans=[[47,61]],no_change=False))
        self.assertEqual(at_alarm(seen,64),at_alarm(rows,64))
