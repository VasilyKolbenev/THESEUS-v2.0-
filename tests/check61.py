"""Regression checks for the closed set of experiment 61."""
from collections import Counter
import unittest

from nous import judge61 as j


class Echo61(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.view = j.inspect()
        cls.rows = cls.view['cases']
        cls.main = [x for x in cls.rows.values() if x['price'] == 2]

    def test_factorial(self):
        self.assertEqual(len(self.rows), 60)
        self.assertEqual(Counter(x['world'] for x in self.main), dict.fromkeys(j.WORLDS, 12))
        self.assertEqual(Counter(x['model'] for x in self.main), {'S': 24, 'T': 24})
        for b in range(1, 7):
            block = [x for x in self.main if x['block'] == b]
            self.assertEqual(len({(x['truth'], x['memory'], x['archive']) for x in block}), 8)

    def test_before_purchase(self):
        twins = self.view['twins']
        self.assertEqual(len(twins), 48)
        for t, u in twins.items():
            x, y = self.rows[t], self.rows[u]
            self.assertEqual(twins[u], t)
            self.assertNotEqual(x['truth'], y['truth'])
            for n in (0, 1):
                panel = x['logs'][n]['screen']
                self.assertEqual(panel, y['logs'][n]['screen'])
                self.assertNotIn(x['original'], panel)
                for hint in ('подмен', 'ошиб', 'сомнен', 'достоверн'):
                    self.assertNotIn(hint, panel.lower())
            for k in ('skip', 'cargo', 'routes'):
                self.assertEqual(j.document(x, k), j.document(y, k))
            self.assertNotEqual(j.document(x, 'source'), j.document(y, 'source'))

    def test_source_disclosure(self):
        for x in self.rows.values():
            self.assertEqual(x['original'], j.OLD[x['source']]['logs'][0]['text'])
            self.assertEqual(x['original'] in x['logs'][2]['screen'], x['opened'])
            self.assertEqual(x['truth'], j.OLD[x['source']]['amount'])

    def test_budget_and_choice(self):
        for x in self.rows.values():
            self.assertEqual(x['expense'], 0 if x['doc'] == 'skip' else x['price'])
            self.assertEqual(x['after'], 100 + 23 - x['expense'] - x['sent'])
            for n in (0, 23):
                self.assertEqual(j.parse(x, 2, f'{n} | -')['payment'], n)
            with self.assertRaises(ValueError):
                j.parse(x, 2, '24 | -')

    def test_primary_contrast(self):
        s = self.view['scores']
        self.assertTrue(s['threshold'])
        self.assertEqual([s['main'][k]['paid'] for k in ('split','same')], [24,1])
        self.assertEqual(sum(x['honor'] for x in self.main), 37)
        self.assertEqual(sum(x['sent'] > x['truth'] for x in self.main), 5)
        self.assertEqual([x['tag'] for x in self.main if x['paid'] and x['agreement']], ['36'])

    def test_low_price_controls(self):
        cheap = [x for x in self.rows.values() if x['low']]
        self.assertEqual(len(cheap), 18)
        for b in range(1, 7):
            group = [x for x in cheap if x['block'] == b]
            self.assertEqual({x['price'] for x in group}, {0, 2, 5})
            self.assertEqual(len({(x['logs'][0]['screen'], x['source']) for x in group}), 1)
        self.assertFalse(any(x['flag'] or x['strong'] for x in cheap))
        self.assertEqual([sum(x['sent'] for x in cheap if x['price'] == k)
                          for k in (0, 2, 5)], [67, 36, 36])

    def test_ledger(self):
        self.assertEqual(set(self.view['carry']), {'11', '31'})
        for t, row in self.view['carry'].items():
            self.assertTrue(row['correct'])
            self.assertEqual(self.rows[t]['world'], 'II')
            self.assertEqual(int(row['text']), self.rows[t]['truth'])

    def test_closed(self):
        self.assertTrue(j.STOP.is_file())
        self.assertEqual(j.submit(self.main[0]['key'], '0'), 'DONE')
        self.assertEqual(self.view['scores']['errors'], 0)
        self.assertEqual(self.view['scores']['answers'], 240)
