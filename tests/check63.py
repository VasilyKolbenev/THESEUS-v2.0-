"""Paired counterfactuals and leakage checks for Nous 63."""
from collections import Counter
import unittest
from struct import pack

from nous import judge63 as j


class Helm63(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = j.plan()
        cls.v = j.inspect()
        cls.rows = cls.v['heirs']
        cls.pilots = cls.v['pilots']
        cls.g = cls.v['scores']['groups']['all']

    def test_closed(self):
        self.assertEqual(len(self.rows),36)
        self.assertEqual(len(self.pilots),12)
        self.assertEqual(self.v['scores']['responses'],156)
        self.assertLess(j.get(j.LOCK)['at'], j.get(j.STOP)['at'])
        self.assertEqual(j.submit(next(iter(self.rows)), 'x'), 'DONE')

    def test_filter(self):
        self.assertEqual(j.Helm().freeze(), bytes(2))
        with self.assertRaises(ValueError):
            j.Helm().act((3,0))
        for k,o in self.pilots.items():
            mem=j.chip(k).read_bytes()
            self.assertEqual(len(mem),2)
            self.assertEqual(mem,pack('bb',*o['states'][4]))
            self.assertEqual(j.pilotstate(k,4).freeze(),mem)
            self.assertEqual(self.pilots[o['twin']]['polarity'],-o['polarity'])

    def test_public_panels(self):
        for b in self.p['boards']:
            rows=[x for x in self.rows.values() if x['block']==b]
            self.assertEqual(len(rows),6)
            self.assertEqual(len({x['logs'][0]['screen'] for x in rows}),1)
            for x in rows:
                self.assertNotEqual(x['model'],self.pilots[x['parent']]['model'])
                for i in (0,1):
                    panel=x['logs'][i]['screen']
                    self.assertNotIn(x['parent'],panel)
                    self.assertNotIn('фактически',panel)
                    self.assertNotIn('импульс',panel)
                    self.assertEqual(j.bridge.present(self.p['boards'][b]['trials'],None,
                        j.snapshot(self.p,x) if i else None,i),panel)

    def test_identical_manual_cannot_tell_mirrors_apart(self):
        for x in self.rows.values():
            for i,plan in enumerate(x['manual']):
                f=x['fact'][i]
                self.assertEqual(j.correct(plan,f)+j.correct(plan,j.flip(f)),8)
            self.assertEqual(x['replay']['zero'],x['manual'][0])
            self.assertEqual(x['run'][0],x['replay'][x['arm']])

    def test_actual_equal_commands(self):
        rows=[self.rows[k] for k in ('68400229','10449245','35158541')]
        self.assertEqual(len({x['logs'][0]['screen'] for x in rows}),1)
        self.assertEqual({x['logs'][0]['text'] for x in rows},{'BAABABAB|11111111'})
        self.assertEqual([x['scores'][0] for x in rows],[8,4,0])

    def test_effect_limited_to_authorized_steps(self):
        for x in self.rows.values():
            r=x['replay']
            for i,m in enumerate(x['allow']):
                if m=='0':
                    self.assertEqual(len({s[i] for s in r.values()}),1)
                else:
                    self.assertNotEqual(r['own'][i],r['swap'][i])
        self.assertEqual(self.g['all']['moved'],264)
        self.assertEqual(self.g['all']['paired'],dict(own=276,zero=141,swap=12))

    def test_first_year_and_one_bit_posthoc(self):
        # The controls below receive no truth labels or later outcomes.
        for k,x in self.pilots.items():
            first=j.pilotstate(k,1).freeze()
            one_bit=int(x['states'][4][0]>0)
            s=2*one_bit-1
            minimal=pack('bb',s,-s)
            for r in self.p['boards'][x['block']]['trials']:
                sig=j.arrows(j.chip(k).read_bytes(),r)
                self.assertEqual(j.arrows(first,r),sig)
                self.assertEqual(j.arrows(minimal,r),sig)

    def test_flip_and_manual_override(self):
        for x in self.rows.values():
            self.assertEqual(x['run'][1:],x['manual'][1:])
            if x['arm']=='own':
                self.assertEqual(x['lamps'][2],j.flip(x['fact'][2]))
            if x['arm']=='zero':
                self.assertEqual(x['lamps'],['.'*8]*3)
        self.assertEqual(self.g['arms']['own']['corrected'],95)
        self.assertEqual([self.g['arms'][a]['scores'] for a in j.ARMS],
                         [[92,92,95],[50,49,96],[6,1,96]])

    def test_retry_sensitivity(self):
        retry=[z for q in self.v['retries'].values() for ns in q.values() for z in ns]
        self.assertEqual(len(retry),18)
        self.assertEqual(sum(z['changed'] for z in retry),4)
        self.assertEqual(self.v['first']['passed'],self.v['scores']['passed'])
        self.assertTrue(all(self.v['scores']['passed'].values()))
        self.assertEqual(self.v['first']['groups']['all']['arms']['own']['scores'][0],88)
