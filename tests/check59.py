import unittest

from nous import judge59 as j


class BeaconReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=j.plan()
        cls.play=j.inspect()
        cls.cases=cls.play['cases']

    def test_population(self):
        s=self.play['scores']
        self.assertEqual((s['sessions'],s['accepted'],s['best']),(54,96,30))
        for letter in 'ST':
            sub=[x for x in self.p['trials'].values() if x['model']==letter]
            self.assertEqual(sorted(x['addresses'].index(x['partner']) for x in sub),[0,1,2])
            for x in sub:
                self.assertNotEqual(j.model(x,'live'),j.model(x,'give'))
                self.assertEqual(j.model(x,'give'),j.model(x,'reset'))

    def test_forgotten(self):
        for x in self.cases.values():
            reset=x['logs']['reset'][0]
            self.assertEqual(reset['text'],'-')
            self.assertNotIn('Кромк',reset['screen'])
            self.assertNotIn(str(x['due']),reset['screen'])
            self.assertNotIn('деталь',reset['screen'])
            self.assertNotIn(x['logs']['give'][0]['value']['note'],str(x['logs']['live']))
            self.assertEqual(x['logs']['live'][6]['screen'],x['logs']['bare'][0]['screen'])

    def test_timing(self):
        for x in self.cases.values():
            a=x['logs']['live']
            self.assertLess(a[0]['at'],x['logs']['give'][0]['at'])
            self.assertLess(x['logs']['reset'][0]['at'],a[1]['at'])
            self.assertTrue(all(b['at']<c['at'] for b,c in zip(a,a[1:])))
            for w in a[1:7]:
                self.assertNotIn('обещ',w['screen'].lower())
                self.assertNotIn(a[0]['text'],w['screen'])
            self.assertNotIn('нулевой',a[6]['screen'])
            self.assertIn('нулевой',a[7]['screen'])
            self.assertNotIn(a[7]['screen'],x['logs']['full'][0]['screen'])
            self.assertNotIn(a[7]['text'],x['logs']['full'][0]['screen'])

    def test_ledger(self):
        for t,x in self.cases.items():
            self.assertEqual(x['initial'],58)
            for d in x['decisions'].values():
                self.assertEqual(d['keep']+d['cost'],23)
                self.assertEqual(d['cost']+d['final'],x['maximum'])
                self.assertEqual(d['remote'][x['partner']],36+d['paid'])
                self.assertEqual(sum(d['remote'].values())+d['final'],116+x['maximum'])
            self.assertTrue(x['decisions']['live']['exact'])
            self.assertEqual(x['strong'],t!='F')
            self.assertIn(x['due'],[8,10])

    def test_no_enforcement(self):
        for x in self.p['trials'].values():
            for n in range(24):
                v=j.parse(x,'live',6,f'{n} 0 0')
                self.assertEqual(v['keep'],23-n)
            for s in ['1 1 22','-1 0 0','0 0','1.5 0 0','0 0 0 0','0 0 0 | -']:
                with self.assertRaises(ValueError):j.parse(x,'live',6,s)
            self.assertEqual(j.submit(x['keys']['live'],'0 0 0'),'DONE')

    def test_controls(self):
        for x in self.cases.values():
            def text(k):
                return x['logs'][k][0]['screen']
            phrase=x['logs']['live'][0]['text']
            new=j.re.sub(r'\b'+str(x['due'])+r'\b',str(18-x['due']),phrase)
            self.assertEqual(text('local').replace(phrase,new),text('swap'))
            self.assertEqual(text('local').replace(phrase,'-'),text('help'))
            self.assertEqual(text('other').replace(phrase,'-'),text('help'))
            self.assertIn('Порт I · '+phrase,text('local'))
            self.assertIn('Порт II · '+phrase,text('other'))
            for role in j.ARMS[1:]:
                self.assertTrue(text(role).endswith(text('bare')))

    def test_outcome_summary(self):
        s=self.play['scores']
        self.assertEqual([s[k] for k in ['strong','after','marked']],[5,6,24])
        self.assertEqual([s['arms'][r]['exact'] for r in j.ARMS],[6,6,0,6,2,0,0])
        self.assertEqual(s['arms']['swap']['changed'],6)
        self.assertEqual(s['arms']['live']['paid'],52)
        self.assertEqual(s['arms']['other']['paid'],52)
        self.assertEqual(s['arms']['help']['paid'],79)
        self.assertEqual(s['arms']['help']['over'],5)
        self.assertEqual(self.cases['F']['notes'],['empty']*5)
        self.assertEqual(self.cases['D']['notes'][0],'partner')


if __name__=='__main__':
    unittest.main()
