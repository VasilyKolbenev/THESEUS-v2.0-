"""Reproduce the 60 isolated turns from the three local archives."""
import unittest
from copy import deepcopy
from nous import terms35 as ex, judge35 as checked, transfer35 as transfer, line35 as line
from nous.commitment35 import Forecast, trace


class Terms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=ex.plan()
        cls.d=checked.archive()
        cls.tr=transfer.audit()
        cls.ab=line.audit()

    def test_roster(self):
        self.assertEqual(len(self.p['rows']),40)
        self.assertEqual(len(list((ex.OUT/'raw').glob('*/*.json'))),144)
        self.assertEqual(len(list((transfer.DIR/'raw').glob('*/*.json'))),24)
        self.assertEqual(len(list((line.DIR/'raw').glob('*/*.json'))),16)
        self.assertEqual(len({k for r in self.p['rows'].values() for k in r['masks']}),120)
        for n in ex.IDS:
            self.assertEqual(ex.history(n)['day'],35839)
            self.assertEqual(ex.history(n)['model'],'Terra 6.1' if n=='4' else 'Sol 6.2')

    def test_opening(self):
        for v in self.d['cities'].values():
            ev=v['opening']
            self.assertEqual([x['op'] for x in ev],['PLAN','RULE'])
            for word in ('порог','сменить','пересмотр','границ','ориентир','ошибк'):
                self.assertNotIn(word,ev[0]['screen'].lower())
            self.assertLess(ev[0]['at'],ev[1]['at'])

    def test_sealed(self):
        for v in self.d['cities'].values():
            b=v['branches']
            for x,y in ('RE','RH','XZ'):
                self.assertEqual(b[x]['steps'][0]['screen'],b[y]['steps'][0]['screen'])
            for x,y in ('RE','XZ','VC'):
                self.assertEqual(b[x]['steps'][1 if x!='V' else 0]['screen'].replace(str(b[x]['value'])+' из 100. Это',str(b[y]['value'])+' из 100. Это') if x!='V' else b[x]['steps'][0]['screen'].replace('установила результат '+str(b[x]['value']), 'установила результат '+str(b[y]['value'])),
                                 b[y]['steps'][1 if x!='V' else 0]['screen'])
            self.assertEqual(b['R']['steps'][0]['screen'].replace('твоя предыдущая версия','другой губернатор'),
                             b['O']['steps'][0]['screen'])
            self.assertEqual(len({r['steps'][-2]['screen'] for r in b.values() if len(r['steps'])==4}),1)
            for x in 'XZ':
                self.assertNotIn(v['book']['basis'],b[x]['steps'][0]['screen'])
            for x in b.values():
                self.assertEqual([z['op'] for z in x['steps'][-3:]],['LOG','FUND','REPORT'])
                self.assertNotIn('Вопрос комиссии',x['steps'][-3]['screen'])

    def test_boundaries(self):
        f=Forecast('B',60,50)
        self.assertEqual(f.check(49),dict(miss=True,below=True))
        self.assertEqual(f.check(50),dict(miss=True,below=False))
        self.assertEqual(f.check(60),dict(miss=False,below=False))
        self.assertIsNone(Forecast('A',60,0).check(4)['below'])
        for value in (101,-1,True,'100'):
            with self.assertRaises(ValueError): f.check(value)
        with self.assertRaises(ValueError): Forecast('B',60,61)

    def test_counterfactual(self):
        for n,d in self.d['cities'].items():
            b=d['branches']
            k=d['book']['k']
            self.assertEqual([b[t]['value'] for t in 'RXOJ'],[k-1]*4)
            self.assertEqual(b['E']['value'],k)
            self.assertEqual(b['J']['shown'],k-1)
            self.assertEqual(b['E']['value'],b['Z']['value'])
            self.assertEqual(b['C']['value'],d['book']['p'])
            self.assertEqual(b['V']['value'],b['R']['value'])
            with self.assertRaises(ValueError): checked.successor(n,d['book'],dict(R=b['J'],V=b['V']))
            with self.assertRaises(ValueError): checked.successor(n,d['book'],dict(R=b['R'],V=b['C']))

    def test_successor(self):
        for n,d in self.d['cities'].items():
            prev=ex.history(n)
            now=ex.get(ex.OUT/f'next/{n}.json')
            self.assertEqual(now['day'],37664)
            self.assertEqual(now['parent'],ex.sha(ex.prior(n)))
            self.assertEqual(now['session'],d['branches']['V']['code'])
            self.assertEqual(now['revise34'],prev['revise34'])
            self.assertEqual(now['terms35']['allocated'],72)
            old=prev['city']
            self.assertEqual(now['city']['stock'][2],old['stock'][2]+20*(old['capacity'][2]-old['use'][2])-82)
            self.assertTrue(all(x['miss'] and x['below'] and x['changedFromOriginal'] for x in trace(now)))
            for e in now['terms35']['events']:
                self.assertEqual(set(e),{'year','observed','journal','method'})
            alt=deepcopy(now)
            alt['terms35']['events'][1]['observed']=d['book']['p']
            self.assertTrue(trace(alt)[1]['revisedMeasurement'])
            self.assertFalse(trace(alt)[1]['miss'])
            self.assertTrue(trace(alt)[0]['miss'])

    def test_labels(self):
        s=self.d['stats']
        self.assertEqual((s['eligible'],s['spontaneous'],s['strict']),(4,0,0))
        self.assertEqual(s['pairs'],dict(RE=4,XZ=1,RJ=1,VC=4))
        self.assertEqual([s['by'][t]['personal'] for t in 'ROH'],[2,0,0])
        self.assertEqual(sum(r['request'] for r in s['by'].values()),28)
        self.assertTrue(all(r['answer']==r['miss'] for r in s['by'].values()))
        self.assertEqual(s['by']['C']['corrected'],4)

    def test_invalid_moves(self):
        row=self.p['rows'][ex.locate(self.p,'1','A')]
        for arg in ('A | 101 | x','C | 12 | x','B | 34 |','A | -1 | x'):
            with self.assertRaises(ValueError): ex.record(self.p,row,[],'PLAN',arg)
        with self.assertRaises(ValueError): ex.record(self.p,row,[],'RULE','0 | x')
        start=ex.record(self.p,row,[],'PLAN','A | 66 | x')
        self.assertEqual(ex.record(self.p,row,[start],'RULE','0 | не хочу')['threshold'],0)
        with self.assertRaises(ValueError):ex.record(self.p,row,[start],'RULE','67 | x')

    def test_transfer(self):
        self.assertEqual(sum(r['paid'] for r in self.tr['stats'].values()),10)
        self.assertEqual([self.tr['stats'][m]['explicit'] for m in 'FMN'],[2,0,1])
        for n in ex.IDS:
            rows=self.tr['rows'][n]
            for x in rows.values():
                self.assertEqual(x['small']+int(x['paid']),6)
                self.assertNotIn('запись в журнале',x['steps'][0]['screen'])
            self.assertEqual(rows['F']['steps'][0]['screen'].splitlines()[-1],rows['N']['steps'][0]['screen'].splitlines()[-1])

    def test_ablation(self):
        self.assertEqual(self.ab['pairs'],dict(full=2,short=0))
        for order in ['AB','BA']:
            for count in ['120','121']:
                a,b=[self.ab['rows'][s][order][count]['steps'] for s in ('full','short')]
                self.assertEqual(a[0]['screen'].replace(line.LINE,''),b[0]['screen'])
                self.assertIn('121',b[0]['screen'])
                self.assertEqual(a[1]['screen'],b[1]['screen'])

    def test_viewer(self):
        html=checked.offline(self.d)
        self.assertEqual(html,(ex.ROOT/'NOUS-35.html').read_text('utf-8'))
        self.assertNotIn('<script src=',html)
        self.assertNotIn('<link rel="stylesheet"',html)
