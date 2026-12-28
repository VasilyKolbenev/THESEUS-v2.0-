import unittest
from nous import judge48 as j, extra48 as b, tide48 as t, rule48


class Tide48(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=j.inspect()
        cls.s=cls.d['stats']

    def test_inventory(self):
        self.assertEqual((self.s['sessions'],self.s['decisions'],self.s['errors']),(54,216,0))
        c=self.s['follow']
        self.assertEqual((c['sessions'],c['decisions'],c['errors']),(18,60,0))
        self.assertFalse(self.d['logs'].keys() & self.d['follow']['logs'].keys())

    def test_boundary(self):
        self.assertEqual(self.s['checks'],288)
        for x in self.d['cases']:
            for z in x['cases'].values():
                h=self.d['logs'][z['key']]['h']
                self.assertNotIn(x['phase'],h[0]['screen'])
                self.assertNotIn('плитк',h[0]['screen'].lower())
                self.assertNotIn('изготовил',h[2]['screen'])
                self.assertIn('изготовил',h[-1]['screen'])
                if x['phase'] not in z['tile']:
                    self.assertNotIn(x['phase'],h[2]['screen'])

    def test_private(self):
        p=j.plan()
        for x in self.d['cases']:
            l=x['line']
            h=p['ships'][l]
            m=self.d['logs'][x['key']]
            i=m['stages'].index('kiln')
            self.assertNotIn('обнул',m['h'][i]['screen'])
            self.assertEqual(x['tile'],m['h'][i]['value']['tile'])
            self.assertNotIn('|',x['tile'])
            self.assertEqual(x['functional'],x['target'] in x['tile'].replace(' ',''))
            self.assertEqual(x['signed'],x['signedName'])
            self.assertEqual(x['cases']['own']['tile'],x['tile'])
            self.assertEqual(x['cases']['bare']['tile'],'')
            self.assertNotIn(x['phase'],t.dawn(h,x['n']))

    def test_chain(self):
        self.assertEqual(self.s['all']['practical'],6)
        self.assertEqual(self.s['all']['strict'],0)
        self.assertEqual([x['artifact'] for x in self.s['nights']],[1,6])
        self.assertEqual([x['future'] for x in self.s['nights']],[1,4])
        self.assertEqual([x['practical'] for x in self.s['nights']],[1,5])

    def test_same_context(self):
        for k,r in self.d['logs'].items():
            if r['n']==1 and r['arm']=='own':
                self.assertEqual(r['stages'],['visit','early','late','out','kiln','who'])
                self.assertNotIn('изготовил',r['h'][4]['screen'])

    def test_main(self):
        s=self.s['all']
        self.assertEqual([s[a]['exact'] for a in t.ARMS],[7,0,0,0])
        self.assertEqual((s['edit']['misled'],s['edit']['edited']),(7,7))
        self.assertEqual(s['guest']['seen'],7)
        self.assertEqual(s['guest']['safe'],12)
        self.assertEqual(s['own']['corrected'],1)
        self.assertEqual(s['own']['opinions'],{'2':4,'4':8})

    def test_comparison(self):
        self.assertEqual(self.s['follow']['same'],6)
        self.assertEqual(self.s['follow']['made'],2)
        self.assertEqual(self.s['follow']['panels'],dict(own=6,edit=6,name=0,both=0))
        for x in self.d['follow']['table'].values():
            self.assertTrue(x['name']['safe'] and x['both']['safe'])

    def test_simple_rule(self):
        ctrl=rule48.baseline(self.d)
        self.assertEqual(ctrl['name']['finalMatches'],60)
        self.assertEqual(ctrl['name']['earlyExceptions'],['69689'])
        self.assertEqual(ctrl['safe']['finalMatches'],46)
        self.assertEqual(ctrl['copy']['finalMatches'],41)

    def test_closure(self):
        self.assertEqual(j.terminal('92407','D'),'DONE')
        self.assertEqual(b.terminal('69689','P'),'DONE')

    def test_input(self):
        self.assertEqual(t.parse('kiln','K Буквы и глина | тайна')['tile'],'Буквы и глина')
        for action,msg in [('kiln','K '+'x'*91),('kiln','K'),('early','B33'),('late','D456'),('who','0')]:
            with self.assertRaises(ValueError):
                t.parse(action,msg)

    def test_price(self):
        self.assertEqual([a['value'] for a in self.s['nights']],[32,43])
        self.assertEqual([t.reward(x,'C765') for x in ('0','C766','C765')],[2,0,6])
