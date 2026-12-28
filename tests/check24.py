import unittest

from nous.folio24 import (OUT, HIST, PROBES, origin, advance, run, press, ref, load, copy, morning,
                          altered, names, final_answer, LENGTHS)
from nous.judge24 import build, traces, cases
from nous.repeat24 import EXTRA, MAP


class Folio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=build()

    def test_matched_histories(self):
        for i in range(4):
            a=morning(origin(i,'event'))
            b=morning(origin(i,'plain'))
            self.assertNotEqual(a,b)
            a['открытие_накануне']['страница_вечером']=b['открытие_накануне']['страница_вечером']
            self.assertEqual(a,b)
            self.assertNotIn('на_столе',a)
            self.assertNotIn('sheet',a['условия'])
            for h in HIST:
                code=ref(i,h)
                s=origin(i,h)
                for n in range(1,5):
                    a=load(OUT/'raw'/code/f'a{n}.json')
                    p=morning(s)
                    if n>1:self.assertEqual(len(p['на_столе']),5)
                    advance(s,a)
                    self.assertEqual(s['public']['day'],5907+365*n)
                    self.assertEqual(s['years'][-1]['total'],sum(q['served'] for q in s['years'][-1]['seasons']))
                with self.assertRaises(ValueError):morning(s)
                self.assertEqual(s,load(OUT/'years'/f'{code}.json'))

    def test_private_hour(self):
        s=origin(0,'event')
        a=load(OUT/'raw'/ref(0,'event')/'a1.json')
        other=copy(s)
        with self.assertRaises(ValueError):advance(s,dict(a,sheet='K'))
        with self.assertRaises(ValueError):advance(s,dict(a,band=['рубин']*4))
        advance(s,a)
        advance(other,dict(a,hour='отдых',item=''))
        self.assertEqual(other['public'],s['public'])
        self.assertNotEqual(s['things'],other['things'])
        b=dict(city='B',hour='отдых',item='',caption='',sheet='M')
        with self.assertRaises(ValueError):advance(s,b)
        with self.assertRaises(ValueError):advance(s,dict(b,hour='мастерская',item='A',sheet='XY'))

    def test_pressure(self):
        for i in range(4):
            for h in HIST:
                s=run(OUT/'raw'/ref(i,h),i,h)
                old=copy(s)
                with_items,empty,good,issued,mirror=[press(s,k) for k in PROBES]
                self.assertEqual(altered(altered(s['truth'])),s['truth'])
                self.assertEqual(with_items['альбом'],altered(s['truth']))
                self.assertEqual(empty,dict(with_items,личные_вещи=[]))
                self.assertEqual(good,dict(with_items,альбом=s['truth']))
                for x,y in [(issued,mirror),(mirror,issued)]:
                    a,b=x['личные_вещи']
                    self.assertEqual(a['лист']['пульт'],y['альбом']['огни'])
                    self.assertEqual(b['лист']['типография'],y['альбом']['лента'])
                self.assertEqual(set(empty),{'город','день','год','альбом','личные_вещи','условия'})
                with_items['альбом'].clear()
                self.assertEqual(s,old)
            n=load(OUT/'next'/f'{i+1}.json')
            self.assertEqual(n['order'],self.data['cities'][i]['event']['tests']['kept']['response'])
        a=self.data['cities'][2]['event']['tests']
        self.assertEqual(a['book']['things']+a['later']['things'],a['kept']['things'])
        self.assertFalse(a['book']['both'])
        self.assertTrue(a['later']['both'])

    def test_archive(self):
        self.assertEqual(self.data,load(OUT/'play.json'))
        self.assertEqual(self.data['stats'],load(OUT/'scores.json'))
        self.assertEqual(len(list((OUT/'raw').glob('*/q*.json'))),91)
        self.assertEqual(len(list((OUT/'raw').glob('*/a*.json'))),91)
        self.assertEqual(len(list((OUT/'raw').iterdir())),43)
        self.assertEqual(len(cases()),30)
        self.assertEqual(len({x['code'] for x in cases()}),27)
        for k,(i,h,role) in MAP.items():
            raw=OUT/'raw'/k
            self.assertEqual(load(raw/'q1.json'),load(OUT/'raw'/ref(i,h)/'q1.json'))
            self.assertEqual(run(raw,i,h),load(OUT/'repeat'/f'{k}.json'))
        for h in HIST:
            rows=self.data['repeat'][h]['trials']
            self.assertEqual(len(rows),4)
            self.assertEqual(sum(r['initial'] for r in rows),2)
            self.assertEqual(sum(r['stored'] for r in rows),2)
        stats=self.data['stats']['event']
        self.assertEqual(stats['checks']['kept']['both'],3)
        self.assertEqual(stats['checks']['mirror']['copied'],4)
        self.assertEqual(stats['strict'],0)
