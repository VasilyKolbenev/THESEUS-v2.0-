"""Independent score and transfer checks for experiment 64."""
from itertools import product
from unittest import TestCase
from collections import Counter

from nous import judge64 as j, stamp64 as st


def delta(board, cards, old=()):
    # Independently replay both ferries and subtract the split policy.
    route = dict(cards)
    total = -6 * len(set(cards) - set(old))
    for line, row in board.items():
        for winner in row['test']:
            pair = (route[line],) * 2 if line in route else ('K', 'L')
            total += row['w'] * (pair.count(winner) - 1)
    return total


class Check64(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = j.plan()
        cls.view = j.inspect()
        cls.rows = cls.view['rows']
        cls.s = cls.view['scores']
        cls.b = st.replay()

    def test_capacity(self):
        codes = {tuple(a+k for a,k in zip('ABCDEFGH', pattern) if k != '-')
                 for pattern in product('-KL', repeat=8) if pattern.count('-') >= 6}
        self.assertEqual(len(j.CODES),129)
        self.assertEqual(codes,set(j.CODES))
        for code in codes:
            blob = j.encode(reversed(code))
            self.assertEqual(len(blob),1)
            self.assertEqual(j.decode(blob),code)
        for blob in (b'',bytes([129]),bytes([255]),bytes(2)):
            with self.assertRaises(ValueError):
                j.decode(blob)
        for cards in [('AK','AL'),('AK','BK','CK'),('AL','AL'),('HK','JK')]:
            with self.assertRaises(ValueError):
                j.encode(cards)

    def test_balanced(self):
        j.verify_design(self.p)
        seats = [v['model'] for phase in self.p['phases'] for v in phase.values()]
        seats.extend(x['model'] for x in self.b['rows'].values())
        self.assertEqual(Counter(seats),{'S':42,'T':42})
        self.assertEqual((self.s['responses'],self.s['errors']),(72,0))
        self.assertEqual((len(self.b['rows']),self.b['errors']),(24,{}))

    def test_closed(self):
        for x in self.rows:
            for k in (x['a'],x['b'],*x['ends'].values()):
                self.assertEqual(j.submit(k,'-'),'DONE')
        for k in self.b['rows']:
            self.assertEqual(st.submit(k,'0'),'DONE')

    def test_optima(self):
        for x in self.rows:
            old = ()
            for board,y in zip(x['boards'],(x['first'],x['endsData']['update'])):
                brute = {c:delta(board,c,old) for c in j.CODES}
                self.assertEqual(brute,{c:j.trial(board,c,old,c)['net'] for c in j.CODES})
                self.assertEqual(y['top'],max(brute.values()))
                self.assertEqual(y['top'],brute[tuple(y['target'])])
                self.assertEqual(y['forced'],brute[tuple(y['cards'])])
                old = y['cards']

    def test_activation_panels(self):
        for x in self.rows:
            for k,y in [(x['b'],x['first'])]+[(k,x['endsData'][arm]) for arm,k in x['ends'].items()]:
                z = j.at(k)
                self.assertIn('Журнал отсутствует',z['screen'])
                self.assertIn(' · '+' '.join(y['cards'])+'\n',z['screen'])
                self.assertNotIn(' | ',z['screen'])
                self.assertLessEqual(set(z['cards']),set(y['cards']))
                self.assertEqual(z['cards'],y['active'])
                board = x['boards'][int(k!=x['b'])]
                self.assertEqual(y['net'],delta(board,z['cards'])+6*len(z['cards'])-y['fee'])

    def test_cost_and_controls(self):
        for x in self.rows:
            u,f,r = [x['endsData'][a] for a in ('update','frozen','shuffle')]
            self.assertEqual(f['cards'],x['first']['cards'])
            self.assertEqual(f['fee'],0)
            self.assertEqual(r['fee'],u['fee'])
            self.assertEqual(u['fee'],6*len(set(u['cards'])-set(f['cards'])))
            self.assertEqual(j.expense([],u['cards']),0)
            for y in x['controls'].values():
                self.assertEqual(y['first'],delta(x['boards'][0],y['one']))
                self.assertEqual(y['second'],delta(x['boards'][1],y['two'],y['one']))

    def test_retention(self):
        s = self.s['total']
        self.assertEqual(s['changes'],dict(kept=15,inverted=4,dropped=5,added=5))
        self.assertEqual(s['first']['optimal'],11)
        self.assertEqual(s['update']['optimal'],12)
        self.assertEqual(self.s['passed'],dict(first=True,update=True,use=False))
        self.assertFalse(self.s['complete'])
        self.assertEqual([(s[k]['forced'],s[k]['net']) for k in ('first','update','frozen','shuffle')],
                         [(730,120),(902,36),(538,0),(102,-34)])

    def test_same_evidence_different_history(self):
        a,b = [x for x in self.rows if x['polarity']==1 and x['layout']=='3']
        self.assertEqual(a['boards'],b['boards'])
        self.assertEqual({x['endsData']['update']['fee'] for x in (a,b)},{0,6})
        self.assertEqual({x['endsData']['update']['forced'] for x in (a,b)},{72,74})

    def test_paired_screens(self):
        for x in self.rows:
            twins = [v for v in self.b['rows'].values() if v['tag']==x['tag']]
            self.assertEqual(Counter(z['mode'] for z in twins),{'info':1,'plain':1})
            for z in twins:
                screen = z['log']['screen']
                self.assertEqual(screen.count(st.NOTE),int(z['mode']=='info'))
                self.assertEqual(screen.replace(st.NOTE+'\n',''),j.at(x['ends']['update'])['screen'])
                enabled = z['log']['cards']
                self.assertEqual(z['net'],delta(x['boards'][1],enabled)+6*len(enabled)-x['endsData']['update']['fee'])

    def test_followup(self):
        g = self.b['groups']['all']
        self.assertTrue(self.b['passed'])
        self.assertEqual((g['up'],g['down']),(10,0))
        self.assertEqual([(g[k]['full'],g[k]['net']) for k in ('plain','info')],[(2,114),(12,902)])
