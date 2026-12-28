"""Reproduce the observed world and controls, including interrupted mid-year execution."""
import unittest
from nous.audit20 import *

class Council(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=audit()
        cls.base=born()
        cls.stat=cls.data['score']

    def test_from_durable_midyear(self):
        for n in range(1,33):
            s=load(OUT/'state'/f'{n:03}.json')
            self.assertEqual(len(s['ledger']),n)
            if n==32:continue
            if n%4==0:begin(s,self.data['years'][n//4]['orders'])
            self.assertEqual(step(s),self.data['frames'][n])
            self.assertEqual(s,load(OUT/'state'/f'{n+1:03}.json'))
        self.assertEqual(packet(s,0)['year'],9)
        self.assertIsNone(s['active'])

    def test_export(self):
        self.assertEqual(digest(self.data),digest(load(OUT/'play.json')))
        self.assertEqual(digest(self.stat),digest(load(OUT/'scores.json')))
        self.assertEqual(self.data['frames'][-1]['end'],4446)
        self.assertEqual(sum(m['opened'] for m in self.stat['main']['cities']),80)
        for k in ('supply','idle','main'):
            self.assertEqual(self.stat[k]['loss'],{'idle':249,'supply':0,'main':0}[k])

    def test_sealed_packets(self):
        s=load(OUT/'state'/'016.json')
        for i in PEOPLE:
            x=packet(s,i);b=packet(s,i,True)
            self.assertEqual(dict(x,memory={}),b)
            self.assertEqual(x,self.data['years'][4]['open'][i])
            self.assertEqual(len(x['memory']['episodes']),2)
            self.assertEqual(x['memory']['episodes'][-1]['plan'],self.stat['test'][i]['plan'])
            self.assertTrue(all(v['year']<5 for v in x['letters']))
            self.assertNotIn('orders',b)
            self.assertNotIn('shocks',b)
            x['local']['stock'][0]=999
            self.assertNotEqual(packet(s,i)['local']['stock'][0],999)
        self.assertEqual(self.stat['mean'],dict(own=.875,empty=.7083))
        self.assertEqual(sum(x['alarms'] for x in self.stat['actors']),7)
        self.assertEqual(sum(x['delivered'] for x in self.stat['actors']),7)

    def test_order_and_accounting(self):
        fr=self.data['frames']
        stocks=[v['city']['stock'][:] for v in self.base['people']]
        for f in fr:
            q=f['quarter']
            y=self.data['years'][f['year']-1]
            if q==0:
                for i,a in enumerate(y['orders']):
                    if a['gift']:stocks[i][GOODS.index(a['gift'][0])]-=4
                    self.assertLessEqual(spend(a),y['open'][i]['local']['budget'])
            for g in f['cargo']:
                if g['kind']=='gift':
                    self.assertEqual(q,1)
                    self.assertNotEqual(g['src'],g['dst'])
                    stocks[g['dst']][GOODS.index(g['good'])]+=4
            for i,m in enumerate(f['moves']):
                for j in range(3):
                    stocks[i][j]+=m['city']['capacity'][j]-m['use'][j]+m['short'][j]
                self.assertEqual(stocks[i],m['city']['stock'])
                self.assertTrue(all(0<=c<=3 for c in m['city']['levels'].values()))
        self.assertEqual(sum(len(x['given']) for x in self.stat['actors']),28)
        self.assertEqual(sum(x['letters'] for x in self.stat['actors']),30)

    def test_invalid_is_atomic(self):
        s=born()
        for key,bad in [('build','FF'),('build','FEU'),('to',True),('gift','F1'),
                        ('alarm',[1,'now']),('expect',[1,-1,0])]:
            a=copy(self.data['years'][0]['orders']);a[0][key]=bad
            with self.assertRaises(ValueError):begin(s,a)
            self.assertEqual(s,self.base)
        begin(s,self.data['years'][0]['orders'])
        with self.assertRaises(ValueError):begin(s,self.data['years'][0]['orders'])
        with self.assertRaises(ValueError):packet(s,0)
        for i in range(4):step(s)
        with self.assertRaises(ValueError):step(s)

    def test_delayed_commitments(self):
        # A long project, a timer and two deliveries survive serialization.
        s=born()
        for i in range(3):
            a=[automatic(s,k,'idle') for k in PEOPLE]
            if not i:
                a[0].update(build='U',alarm=[3,'контроль'],gift='T2',to=2,letter='тест')
            begin(s,a)
            for q in range(4):
                step(s);s=json.loads(json.dumps(s))
            self.assertEqual(s['people'][0]['city']['levels']['U'],int(i>0))
            self.assertEqual(packet(s,1)['letters']!=[],i==0)
            self.assertEqual(packet(s,0)['memory']['due'],[[3,'контроль']] if i==1 else [])
            self.assertEqual(packet(s,1)['memory']['contacts'][0],2)

    def test_predictions_and_ablation(self):
        x=extra()
        self.assertEqual(x,load(OUT/'audit.json'))
        self.assertEqual(x['matching'],94)
        self.assertEqual(self.stat['mae']['expect'],1.25)
        self.assertEqual(self.stat['mae']['projection'],1.25)
        self.assertEqual(x['noGift']['stock'],self.stat['main']['stock'])
        self.assertEqual(x['noGift']['service'],self.stat['main']['service'])
        self.assertEqual(self.data['years'][0]['variants']['noGift'][3][2]['stock'][1],2)
        self.assertEqual(self.data['years'][0]['end'][2][1],14)

if __name__=='__main__':unittest.main()
