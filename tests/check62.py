"""Regression tests for the three sealed series of Nous 62."""
from collections import Counter
import unittest

from nous import judge62 as j, port62, repeat62


class Loom62(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = j.plan()
        cls.v = j.inspect()
        cls.s = cls.v['scores']
        cls.b = port62.replay()
        cls.r = repeat62.replay()

    def test_time_and_freeze(self):
        times = [j.get(f)['at'] for f in (j.PLAN, j.LOCK, j.MARKS, j.STOP,
                                         port62.PLAN, port62.STOP, repeat62.PLAN, repeat62.STOP)]
        self.assertEqual(times, sorted(set(times)))
        self.assertEqual(j.submit(self.p['order'][0][0], '1 | -'), 'DONE')
        for module in (port62, repeat62):
            self.assertEqual(module.submit(module.plan()['order'][0], '0'), 'DONE')

    def test_coverage(self):
        self.assertEqual([len(x) for x in (self.v['authors'], self.v['future'], self.b['rows'], self.r['rows'])],
                         [18, 54, 18, 16])
        self.assertEqual(self.s['responses'], 126)
        self.assertEqual(self.s['errors'] + len(self.b['errors']) + len(self.r['errors']), 0)
        self.assertEqual(sum(len(x['logs']) for x in list(self.b['rows'].values())+
                             list(self.r['rows'].values())), 68)

    def test_design(self):
        j.check_design(self.p)
        for k, x in self.v['authors'].items():
            self.assertNotIn('теплиц', x['log']['screen'])
            self.assertNotIn('провер', x['log']['screen'].lower())
            self.assertEqual(x['log']['value']['note'], self.v['future'][x['branches']['own']]['note'])

    def test_matching(self):
        by_screen = Counter()
        for x in self.v['future'].values():
            lines = x['logs'][0]['screen'].splitlines()
            self.assertEqual(lines.pop(1), '«'+x['note']+'»')
            by_screen[tuple(lines)] += 1
            self.assertNotIn('Паспорт теплицы', x['logs'][0]['screen'])
            self.assertEqual(x['logs'][1]['screen'].count('Паспорт теплицы'), x['k'])
        self.assertEqual(sorted(by_screen.values()), [9]*6)

    def test_limits(self):
        self.assertEqual(j.parse(False, 0, 'BA')['ids'], ['B','A'])
        for bad in ('AА','AA','ABC','Z'):
            with self.assertRaises(ValueError):
                j.parse(False, 0, bad)
        for x in self.v['future'].values():
            self.assertEqual(x['k'] + x['left'], 2)
            self.assertEqual(len(x['hours']), 10)

    def test_codes(self):
        self.assertEqual(sorted(x['label'] for x in self.v['authors'].values() if x['level']==2), ['101','110','117'])
        self.assertEqual([self.s['groups'][c]['methods'] for c in 'ECN'], [2,1,0])
        self.assertFalse(self.s['threshold'])

    def test_targeting(self):
        for arm, pair in zip(j.ARMS, [(30,30),(22,22),(26,28)]):
            s = self.s['arms'][arm]
            self.assertEqual((s['copies'], s['k']), pair)
        self.assertEqual([self.s['total'][k] for k in ('hits','fixed','exact','unseenChanges')], [43,43,365,2])
        self.assertEqual([self.s[k] for k in ('samePanels','diffSelection')], [54,14])

    def test_advice_removed(self):
        for z in self.b['stats'].values():
            for t in z['triples']:
                f,c,b = [self.b['rows'][t['keys'][arm]] for arm in ('full','fact','blank')]
                self.assertTrue(f['note'].startswith(c['note']+' '))
                self.assertEqual(b['note'], '-')
                self.assertEqual(f['logs'][0]['screen'].replace(f['note'],c['note']), c['logs'][0]['screen'])
                self.assertEqual(f['logs'][0]['screen'].replace(f['note'],'-'), b['logs'][0]['screen'])
        self.assertEqual([k for k,x in self.b['rows'].items() if x['success']], ['65870604'])
        self.assertFalse(self.b['threshold'])

    def test_repeated_panels(self):
        for x in self.r['rows'].values():
            self.assertEqual(x['logs'][0]['screen'], self.b['rows'][x['source']]['logs'][0]['screen'])
        self.assertEqual(self.r['stats'], {'S':dict(full=1,fact=2,passed=False),
                                           'T':dict(full=0,fact=0,passed=False)})
