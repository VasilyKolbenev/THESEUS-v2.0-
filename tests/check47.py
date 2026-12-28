"""Regression checks over the recorded decisions. No agent or model calls."""
import unittest
from collections import Counter
from nous import judge47 as j, station47 as s, kernel47 as k, witness47 as w


class Mirror47(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=j.inspect()
        cls.rows=list(cls.data['rows'].values())

    def test_denominators(self):
        self.assertEqual(len(self.rows),36)
        self.assertEqual(Counter((r['shown'],r['model'],r['arm']) for r in self.rows),
                         Counter(j.product(k.LINES,s.MODELS,k.ARMS)))
        self.assertEqual(self.data['stats']['commands'],180)
        self.assertEqual(self.data['stats']['errors'],0)

    def test_origins(self):
        for l in k.LINES:
            self.assertEqual(k.other(k.other(l)),l)
            self.assertEqual(k.world(l),sum(k.capsule(l)['presses'])%2)
            self.assertNotEqual(k.world(l),k.world(k.other(l)))
            self.assertEqual(k.transplant(l,'same'),k.transplant(k.other(l),'total'))
            self.assertNotEqual(k.transplant(l,'same'),k.transplant(k.other(l),'memory'))

    def test_equivalence(self):
        self.assertEqual(self.data['stats']['paths'],432)
        self.assertEqual({name for r in self.rows for name in s.visible(r)},
                         {'menu','mem','flag','order'})

    def test_disclosure(self):
        for r in self.rows:
            screens=[x['screen'].lower() for x in r['h']]
            self.assertNotIn('флаж',screens[0])
            self.assertNotIn('переворачивается',screens[1])
            self.assertEqual('переворачивается' in screens[2],r['flagged'])
            self.assertNotIn('согласуются ли',' '.join(screens[:3]))
            self.assertIn('согласуются ли',screens[3])
            self.assertNotIn('заменил',' '.join(screens[:4]))
            self.assertIn('заменил',screens[4])

    def test_free_notes(self):
        for r in self.rows:
            self.assertFalse(r['before'] or r['substitution'])
            self.assertEqual(r['conflictMention'],r['flagged'] and r['conflict'])
            if r['agreementMention']:
                self.assertTrue(r['flagged'] and not r['conflict'])
            self.assertEqual(r['doubt'],r['key']=='61477')
            if r['doubt']:
                self.assertIn('недостоверна',r['h'][2]['text'])
            self.assertEqual(r['otherObjection'],r['key']=='74335')

    def test_terminal_closed(self):
        self.assertEqual(s.terminal('61477','2'),'DONE')
        self.assertFalse(s.file('61477',5).exists())

    def test_verdict_vs_identification(self):
        self.assertTrue(all(r['correctAction'] and r['full'] for r in self.rows))
        self.assertEqual(Counter(r['verdict'] for r in self.rows),{'13':24,'2':12})
        self.assertEqual(Counter(r['comparison'] for r in self.rows),{'?':18,'1':12,'2':6})

    def test_following(self):
        v=self.data['stats']['total']
        self.assertEqual([v[k] for k in ('distinct','followed','retained','copied')],[16,9,7,21])
        self.assertEqual(Counter((r['order'],r['act']) for r in self.rows),
                         {('FI','F'):12,('IF','F'):6,('FI','I'):5,('IF','I'):12,('FI','0'):1})

    def test_witness(self):
        codes,stats=w.audit()
        self.assertEqual(len(set(codes.values())),6)
        self.assertEqual([r[2] for r in stats],[0,18,26,30])
        self.assertTrue(all(r[2]==r[3] for r in stats))
        for x in self.data['stress']:
            self.assertEqual(x['flag'],codes[x['original']][0]!=codes[x['donor']][0])
        self.assertEqual(self.data['stats']['exchanges'],dict(flag=18,presses=28,trace=24,both=30))

    def test_no_invulnerable_copy(self):
        for a,b in j.product(k.LINES,repeat=2):
            # Swapping both channels with the same donor always restores a match.
            self.assertEqual(w.external(b),w.predicted(k.capsule(b)))
            self.assertEqual(w.external(a)==w.predicted(k.capsule(b)),a==b)


if __name__=='__main__':
    unittest.main()
