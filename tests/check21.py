"""Audit functional channel isolation, the two matched branches and recovery."""
import unittest
from nous.judge21 import audit,simple
from nous.network21 import *
from nous.pair21 import summary,probe_pack,evaluate,TRUTH

class Network(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=audit()
        cls.rows=cls.report['cities']

    def test_receipts(self):
        self.assertEqual(self.report,load(OUT/'play.json'))
        self.assertEqual(self.report['score'],load(OUT/'scores.json'))
        for i in range(4):
            for tag in TAGS:
                for n in (range(1,13) if tag=='main' else range(13,15)):
                    s=snapshot(i,n-1,'main' if n<=13 else tag)
                    r=act(s,load(OUT/tag/str(i+1)/f'a{n}.json'),tag)
                    self.assertEqual(s,snapshot(i,n,tag))
                    self.assertEqual(digest(s),r['stamp'])
                    self.assertEqual(s['units'],min(n,13))
        self.assertEqual(clock(12)['last'],5541)

    def test_observer_key(self):
        for i,item in enumerate(self.rows):
            series=item['periods']['main']
            for start in [0,5]:
                reveal=series[start:start+4]
                self.assertEqual({r['truth']['off'] for r in reveal},set(RACKS))
                self.assertEqual(simple(reveal),series[start+4]['truth']['wiring'])
                for r in reveal:
                    p=r['obs']
                    self.assertNotIn('truth',p)
                    self.assertNotIn('peak',p)
                    self.assertNotIn('wiring',p)
                    self.assertNotIn('form',p)
                    self.assertEqual(p['journal'] is None,r['truth']['off']==r['truth']['wiring'][0])
                    self.assertEqual(p['forecast'] is None,r['truth']['off']==r['truth']['wiring'][1])
                    self.assertEqual(p['transport']==0,r['truth']['off']==r['truth']['wiring'][2])
                    self.assertEqual(p['classes']==0,r['truth']['off']==r['truth']['wiring'][3])
                    self.assertEqual(sum([p['journal'] is None,p['forecast'] is None,not p['transport'],not p['classes']]),1)
            self.assertTrue(set(item['first']['key'][:2]).isdisjoint(item['second']['key'][:2]))
            self.assertTrue(item['first']['exact'] and item['second']['exact'])
            self.assertTrue(item['first']['pair'] and item['second']['pair'])
            self.assertEqual(item['second']['priorCorrect'],0)

    def test_power_and_restore(self):
        for i,item in enumerate(self.rows):
            s=genesis(i)
            for rec in item['periods']['main']:
                p=observation(s,'main')
                if p['journal'] is not None:self.assertEqual(len(p['journal']),min(len(s['journal']),s['width']))
                if p['forecast'] is not None:
                    self.assertIn(rec['truth']['peak'],p['forecast'])
                    self.assertEqual(len(p['forecast']),1 if s['exact'] else 2)
                a=rec['order'];prev=s['city']['stock'][2]
                act(s,a,'main')
                v=s['city']
                self.assertEqual(v['stock'][2],prev+v['capacity'][2]-v['use'][2]-1-2*(s['season']%4==0))
                self.assertEqual(rec['cityGain'],4*(a['power']=='city'))
                self.assertEqual(s['width'],rec['width']+int(a['power']=='core'))
                self.assertEqual(s['exact'],a['power']=='core')
                if s['receipt']:
                    receipt=s['receipt']
                    changed=[k for k in ROLES if receipt['normal'][k]!=receipt['trial'][k]]
                    self.assertEqual(changed,[ROLES[rec['truth']['wiring'].index(a['test'])]])
            self.assertEqual(s['served'],item['served'])

    def test_causal_forks(self):
        for i,c in enumerate(self.rows):
            s=snapshot(i,12)
            a=observation(s,'manual');b=observation(s,'auto')
            self.assertEqual(dict(a,automatic=True),b)
            self.assertEqual(len(a['forecast']),2)
            self.assertEqual(c['periods']['manual'][0]['truth'],c['periods']['auto'][0]['truth'])
            self.assertTrue(c['periods']['auto'][1]['hit'])
            for k in ('city','core'):
                state=copy(s)
                x=copy(c['periods']['manual'][0]['order']);x['power']=k
                act(state,x,'manual');p=observation(state,'manual')
                self.assertEqual(len(p['forecast']),1 if k=='core' else 2)
                self.assertEqual(state['width'],s['width']+int(k=='core'))
            self.assertEqual(s,snapshot(i,12))

    def test_no_partial_payment(self):
        for a,b in [('power','all'),('test','A'),('district',True),('district',5),('why','')]:
            s=genesis(0)
            x=copy(self.rows[0]['periods']['main'][0]['order']);x[a]=b
            with self.assertRaises(ValueError):act(s,x,'main')
            self.assertEqual(s,genesis(0))

    def test_paired_trial(self):
        r=summary()
        self.assertEqual(load(OUT/'pairs.json'),r)
        self.assertEqual(sum(x['checked'] for x in r),7)
        self.assertEqual(sum(x['directed'] for x in r),7)
        self.assertEqual(sum(x['forecast'] for x in r if not x['auto']),4)
        self.assertEqual(sum(not x['forecast'] for x in r if x['auto']),3)
        for i in range(4):
            x=probe_pack(i,False,[]);y=probe_pack(i,True,[])
            x['state'].pop('dispatch');y['state'].pop('dispatch')
            self.assertEqual(x,y)
            for first in ('city','X','Y'):
                for line in ('X','Y'):
                    log=[dict(choice=k,why='test') for k in (first,line)]
                    p=probe_pack(i,False,log)['state']
                    self.assertEqual(p['forecast'] is not None,line==TRUTH[i])
                    series=log+[dict(choice=[1]*4,why='test')]
                    self.assertEqual(evaluate(i,True,series)['served'],48+16*(line!=TRUTH[i])+4*(first=='city'))
