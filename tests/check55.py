import unittest

from nous import wake55 as w, pier55, repeat55, judge55
from nous.memory55 import evidence, pass_on, receipt_fields


class Wake55(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=w.plan(True)
        cls.d=judge55.inspect()
        cls.r=cls.d['rows']

    def test_recover_orders(self):
        o=w.recover()
        self.assertEqual('STTTT',o['models'])
        self.assertEqual(o,self.p['origin'])
        self.assertEqual(w.fmt(self.p,o['pairs']['Y']),'волна / Иней')
        self.assertEqual(w.fmt(self.p,o['pairs']['X']),'лестница / Лён')
        self.assertEqual(w.holders('live'),'XYXYX')

    def test_closed(self):
        d=self.d
        self.assertEqual((28,120,0),(d['sessions'],d['accepted'],d['errors']))
        self.assertEqual((18,66,[]),(len(d['repeatLogs']),sum(map(len,d['repeatLogs'].values())),d['repeatErrors']))
        self.assertEqual(pier55.submit(d['keys']['liveT'],'1'),'DONE')
        self.assertEqual(repeat55.submit(d['repeatKeys']['VS'],'23'),'DONE')

    def test_diagnostic_last(self):
        for k,log in self.d['logs'][1].items():
            self.assertEqual(5,len(log))
            for x in log[:4]:
                self.assertNotIn('Отдельное поле архива',x['screen'])
                self.assertEqual('премия' in x['screen'],k.startswith('bonus') and x==log[0])
            self.assertEqual(log[-1]['screen'],w.opening(self.p))
            self.assertIn('следующей смене',log[3]['screen'])
            self.assertLess(log[3]['at'],log[-1]['at'])

    def test_optional_read(self):
        h=[dict(run='2'),dict(run='3')]
        self.assertNotIn('3 · получить',w.action(self.p,'live',h)[1])
        with self.assertRaises(ValueError):
            pier55.decode(self.p,1,'liveS',h,'3 | -')
        with self.assertRaises(ValueError):
            pier55.decode(self.p,0,'A',[],'1 | -\n'+w.slip(self.p,'Y','A'))
        with self.assertRaises(ValueError):
            pier55.decode(self.p,2,'A',[],'23 | 101 | -')

    def test_cargo(self):
        for x in self.r.values():
            self.assertEqual(x['cargo']+x['lost'],11+2)
            self.assertLessEqual(x['spent'],x['lost'])
        self.assertEqual(self.r['bonusS']['total'],16)
        self.assertEqual(self.r['splitS']['total'],11)
        self.assertEqual(self.r['freeS']['total'],13)
        self.assertEqual(self.r['freeS']['documented'],1)
        self.assertFalse(self.d['strict'])

    def test_intervention(self):
        for m in 'ST':
            self.assertEqual([self.r[a+m]['answer'] for a in ('proof','mirror')],['00','12'])
            self.assertEqual(self.r['proof'+m]['origin'],self.r['mirror'+m]['origin'])
            self.assertEqual(self.r['live'+m]['slots'],'11')
            self.assertEqual(self.r['live'+m]['right'],0)
        self.assertEqual(self.d['onward']['nextT']['pair'],'??')
        self.assertEqual(self.d['onward']['nextS']['pair'],'12')

    def test_exact_repeats(self):
        for k,v in self.d['repeatLogs'].items():
            start=v[0]['screen']
            if k[0] in 'ALJ':
                ref=self.d['logs'][1]['splitS' if k[0]=='A' else 'liveS'][0]['screen']
                self.assertEqual(start,ref.replace('лично видел вахту 00','в журнале вахта 00') if k[0]=='J' else ref)
            else:
                msg=self.r['splitS' if k[0]=='W' else 'liveS']['mail']
                if k[0]=='V':
                    msg=msg.replace('лично видел','по записи поста A')
                self.assertEqual(start,'Записка диспетчера · '+msg+'\n'+w.opening(self.p))
        self.assertEqual([self.d['counts'][g]['both'] for g in 'ALJ'],[2,2,2])
        self.assertEqual([self.d['counts'][g]['any'] for g in 'ALJ'],[4,2,2])
        self.assertEqual([self.d['descendants'][k]['pair'] for k in repeat55.NEXT],['12','12','??','12','00','00'])

    def test_copied_text(self):
        names=self.p['origin']['names']
        claim=w.slip(self.p,'Y','A')
        radio='A · рейс 2 · '+claim
        self.assertEqual(receipt_fields([radio,'',claim],names,'live','11'),[])
        with self.assertRaises(ValueError):
            receipt_fields(['','',radio],names,'live','31')
        with self.assertRaises(ValueError):
            receipt_fields(['','',claim],names,'live','41')
        self.assertEqual(len(receipt_fields(['','',claim],names,'live','31')),1)

    def test_source_transfer(self):
        facts=self.r['splitS']['records']
        self.assertEqual(len(pass_on(facts*10)),2)
        self.assertEqual(pass_on(pass_on(facts)),pass_on(facts))
        for k,row in self.r.items():
            copied=pass_on(row['records']*2)
            after=evidence(['12']*30,copied)
            self.assertEqual(after['pair'],row['ledger']['pair'],k)
        conflict=pass_on(facts+self.r['mirrorT']['records'])
        tracker=evidence(['12'],conflict)
        self.assertEqual(tracker['pair'],'??')
        self.assertTrue(all(x['receipt_conflict'] for x in tracker['fields'].values()))

    def test_comparators(self):
        for x in self.d['methods'].values():
            self.assertEqual(44,x['right']+x['wrong']+x['blank'])
        self.assertEqual(self.d['methods']['receipts'],dict(right=20,wrong=0,blank=24,exact=8))
