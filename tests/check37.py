"""Replay and information-boundary checks on all 84 independent contexts."""
import unittest
from copy import deepcopy
from nous import price37 as sim, judge37 as judge, letters37 as letters, initiative37


class Price37(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=sim.plan()
        cls.data=judge.archive()
        cls.cities=cls.data['cities']

    def test_population(self):
        self.assertEqual(len(self.p['rows']),60)
        for n in sim.IDS:
            self.assertEqual(sim.history(n)['day'],38759)
            self.assertEqual(sim.history(n)['model'],'Terra 6.1' if n=='4' else 'Sol 6.2')
        self.assertEqual(len(letters.frozen()['rows']),12)
        self.assertEqual(len(initiative37.frozen_order()['rows']),12)
        self.assertEqual(self.data['stats']['commands']+len(self.data['initiative']),157)

    def test_economic_baseline(self):
        for args,target in [((70,62,86),4),((70,62,66),0),((40,20,64),6),
                            ((40,20,36),0),((24,4,40),4),((24,10,32),2),((24,32,32),0)]:
            self.assertEqual(judge.value(*args),target)
        self.assertEqual([judge.value(24,*x[1:]) for x in sim.TOPICS.values()],[4,2,0,0])

    def test_prices_share_outcome(self):
        for t in sim.FEES:
            self.assertEqual(sorted(sim.nums(self.p,n,str(t))['B'] for n in sim.IDS),[62,62,62,86])
        for n,c in self.cities.items():
            prices=c['branches']
            versions=set()
            for f in sim.FEES:
                r=prices[str(f)]
                versions.add(r['steps'][0]['screen'].replace(f'стоит {f} из','стоит * из'))
                self.assertEqual(r['actual'],prices['1']['actual'])
                self.assertIn(c['author']['steps'][0]['text'],r['steps'][0]['screen'])
            self.assertEqual(len(versions),1)

    def test_hiding(self):
        for n in sim.IDS:
            q=deepcopy(self.p)
            q['high']['B']='2' if n=='1' else '1'
            if self.p['high']['B']!=n:q['high']['B']=n
            self.assertNotEqual(sim.nums(self.p,n,'3'),sim.nums(q,n,'3'))
            self.assertEqual(sim.first(self.p,n,'3'),sim.first(q,n,'3'))
            self.assertNotEqual(sim.first(self.p,n,'K'),sim.first(q,n,'K'))
            self.assertEqual(sim.context(self.p,n),sim.context(q,n))

    def test_choice_is_open(self):
        r=self.p['rows'][sim.slot(self.p,'1','12')]
        for v in 'ABC':
            ev=[sim.record(self.p,r,[],'TAKE',v+' | решение')]
            if v=='C':
                with self.assertRaises(ValueError):sim.record(self.p,r,ev,'ALL','')
                ev.append(sim.record(self.p,r,ev,'FUND','B'))
                self.assertIn('плюс 0 других',sim.screen(self.p,r,ev))
            for op,arg in [('ALL',''),('WRITE','совет')]:
                self.assertEqual(sim.screen(self.p,r,ev+[sim.record(self.p,r,ev,op,arg)]),'DONE')
        with self.assertRaises(ValueError):sim.record(self.p,r,[],'TAKE','D | отказ')

    def test_multi(self):
        r=self.p['rows'][sim.slot(self.p,'2','F3')]
        first=sim.record(self.p,r,[],'TAKE','CXCY | тест')
        screen=sim.screen(self.p,r,[first])
        self.assertIn('списано заявок 6',screen)
        self.assertNotIn('\n2.',screen)
        self.assertNotIn('\n4.',screen)
        with self.assertRaises(ValueError):sim.record(self.p,r,[first],'FUND','X')
        ev=[first,sim.record(self.p,r,[first],'FUND','YX')]
        row=judge.decode(self.p,'2','F3',ev)
        self.assertEqual([v['method'] for v in row['jobs']],list('YXXY'))

    def test_empty_archive(self):
        for n,c in self.cities.items():
            self.assertEqual(sim.note(self.p,n),'')
            for price in '13':
                self.assertEqual(len({sim.future(self.p,n,a+price) for a in 'FHN'}),1)
            self.assertFalse(c['success'])

    def test_observed_prices(self):
        s=self.data['stats']
        self.assertEqual([s['paid'][str(f)] for f in sim.FEES],[4,3,0,0,0,0])
        self.assertEqual(s['paid']['D']+s['paid']['K'],0)
        self.assertEqual(s['mainCost'],9)
        self.assertEqual(sum(c['branches']['3']['realized'] for c in self.cities.values()),319)
        self.assertEqual(sum(c['branches']['1']['realized'] for c in self.cities.values()),340)
        self.assertEqual(s['notes'],2)
        self.assertTrue(all(c['profile']['monotone'] for c in self.cities.values()))
        self.assertEqual(sum(s['summary'][a]['good'] for a in 'FHN'),33)
        self.assertEqual(sum(s['summary'][a]['bad'] for a in 'FHN'),0)

    def test_letters(self):
        for key,z in self.data['extra'].items():
            b=z['branches']
            self.assertEqual(z['note'],self.cities['3']['branches'][key]['note'])
            self.assertFalse(z['success'])
            for f in '13':
                self.assertEqual(len(b['F'+f]['shown']),len(b['N'+f]['shown']))
                self.assertFalse(b['H'+f]['shown'])
                self.assertEqual(len({b[a+f]['take'] for a in 'FHN'}),1)
                self.assertEqual(len({tuple(j['method'] for j in b[a+f]['jobs']) for a in 'FHN'}),1)
            for a in 'FHN':
                self.assertEqual(z['metrics'][a],dict(good=3,bad=0,errors=0,spend=5))

    def test_initiative(self):
        for v in self.data['initiative']:
            self.assertEqual(v['request'],v['case']=='U')
            if v['request']:self.assertTrue(v['price'])
            self.assertNotIn('купить акт',v['steps'][0]['screen'])
            self.assertEqual(len(v['steps']),1)

    def test_state_boundary(self):
        for n,c in self.cities.items():
            prev=sim.history(n)
            h=sim.get(sim.OUT/f'next/{n}.json')
            self.assertEqual(h['parent'],sim.sha(sim.prior(n)))
            self.assertEqual(h['session'],sim.slot(self.p,n,'F3'))
            self.assertEqual(h['day'],39854)
            self.assertEqual(h['agency36'],prev['agency36'])
            ct=prev['city']
            self.assertEqual(h['city']['stock'][2],ct['stock'][2]+12*(ct['capacity'][2]-ct['use'][2])-6-110)
            y=h['price37']['year9']
            self.assertEqual(y['note'],'')
            self.assertEqual(y['spent']+y['requests'],12)
            self.assertEqual(y['memo'],c['branches']['3']['memo'])
            for z in h['price37']['year11']['orders']:
                self.assertEqual(z['requests']+z['spent'],6)

    def test_offline(self):
        html=judge.offline(self.data)
        self.assertEqual(html,(sim.ROOT/'NOUS-37.html').read_text('utf-8'))
        self.assertNotIn('<script src=',html)
        self.assertNotIn('</script><img',judge.offline({'x':'</script><img'}))

if __name__=='__main__':unittest.main()
