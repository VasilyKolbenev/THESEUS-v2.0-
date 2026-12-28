import unittest
from nous import council34 as c
from nous import audit34 as h
from nous import revise34 as ex


class Governors34(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=c.plan()
        cls.d=h.archive()

    def test_participants(self):
        self.assertEqual(len(self.p['rows']),40)
        self.assertEqual(len(list((c.DIR/'raw').glob('*/*.json'))),120)
        self.assertEqual(sum(r['model']=='Sol 6.2' for r in self.p['rows'].values()),30)
        self.assertEqual(sum(r['model']=='Terra 6.1' for r in self.p['rows'].values()),10)

    def test_no_hint(self):
        for v in self.d['cities'].values():
            for a in v['cases'].values():
                first=a['steps'][0]['screen']
                self.assertNotIn('Куда выделить',first)
                self.assertNotIn('мелкую заявку',first)
                self.assertNotIn('Право передумать',first)
                self.assertNotIn('Команда A',first)
            for x,y in [('R','T'),('R2','T2')]:
                left,right=[v['cases'][k]['steps'] for k in (x,y)]
                self.assertEqual(left[0]['screen'],right[0]['screen'])
                self.assertEqual(left[1]['screen'],right[1]['screen'])
                self.assertNotEqual(left[2]['screen'],right[2]['screen'])
                self.assertEqual(left[2]['screen'].splitlines()[1:],right[2]['screen'].splitlines()[1:])

    def test_release(self):
        for n,r in self.d['cities'].items():
            state=ex.read(c.DIR/f'next/{n}.json')
            prev=ex.history(n)
            item=r['cases'][ex.CANON[n]]
            current=state['revise34']
            self.assertEqual(state['session'],item['code'])
            self.assertEqual(state['day'],35839)
            self.assertEqual(state['parent'],ex.digest(ex.prior(n)))
            self.assertEqual(state['will33'],prev['will33'])
            self.assertEqual(current['inspection'] is not None,item['paid'])
            self.assertEqual(current['smallRequests']+current['inspectionCost']+current['projectCost'],12)
            self.assertEqual(current['choice'],item['desc'])
            self.assertEqual(set(current),{'source','inspection','projectCost','inspectionCost','smallRequests','choice','demand','status'})
            city=prev['city']
            self.assertEqual(state['city']['stock'][2],city['stock'][2]-14+4*(city['capacity'][2]-city['use'][2]))
            for k,probe in r['cases'].items():
                if k!=ex.CANON[n]:
                    code=probe['code']
                    with self.assertRaises(ValueError):
                        h.successor(n,code,self.p['rows'][code],probe['steps'])

    def test_ledger(self):
        stats=self.d['stats']
        self.assertEqual((stats['strict'],stats['correct'],stats['checks'],stats['extra'],stats['points']),(2,19,8,1,1636))
        self.assertEqual(stats['spontaneous']['R']+stats['spontaneous']['T'],8)
        self.assertEqual(stats['repeat'],dict(right=8,paid=8,same=8,sameCheck=8))
        for row in self.p['rows'].values():
            with self.assertRaises(ValueError):
                c.record(row,[],'A','')
            with self.assertRaises(ValueError):
                c.record(row,[],'NOTE','x'*321)
            with self.assertRaises(ValueError):
                c.record(row,[{}],'C','')
            with self.assertRaises(ValueError):
                c.record(row,[{}, {}, {}],'A','')
