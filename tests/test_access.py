import unittest

from nous.access_control import experiment
from research.check_delta import calculate


class Controls(unittest.TestCase):
    def test_blind_report_and_recovery(self):
        rows = experiment(12)["conditions"]
        self.assertTrue(all(r["public_report_during"] is None for r in rows.values()))
        intact, blocked, erased = [rows[k] for k in ("report_off","access_blocked","weights_erased")]
        self.assertEqual(blocked["brier_during"], erased["brier_during"])
        self.assertEqual(blocked["brier_after_access_returns"], intact["brier_during"])
        self.assertEqual(erased["brier_during"], erased["brier_after_access_returns"])
        self.assertLess(blocked["brier_after_access_returns"], erased["brier_after_access_returns"])

    def test_normal_tail(self):
        for result in calculate()["groups"].values():
            for kind in ("printed","difference"):
                self.assertGreater(result[kind]["two_sided"], 0.89)
                self.assertLess(result[kind]["two_sided"], 0.91)
