import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from nous import station73 as w, archive73 as a,measure73 as m,view73
from nous.life65 import read,sha,save
import contrast73 as extra

class Cedar73(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=a.plan()
        cls.play=m.close()
        cls.rows={x['id']:x for x in cls.play['rows']}
        cls.control=extra.summary()['data']

    def test_histories(self):
        self.assertEqual(len(self.rows),10)
        for v in self.rows.values():
            old=read(w.PREV/v['tag']/v['bio']/'own'/'1-out.json')['state']
            self.assertEqual(old['past'],v['past'])
            self.assertEqual(v['age'],old['age']+4)
        self.assertEqual(self.rows['l1']['past'],{})
        self.assertEqual(self.rows['s0']['past'],self.rows['s2']['past'])

    def test_cost_and_pair(self):
        for v in self.rows.values():
            for kind,arm in v['arms'].items():
                both=arm['cases']
                for use,t in both.items():
                    state=t['state']
                    self.assertEqual(state['charge'],0)
                    self.assertEqual(state['sky'] is None,use=='save')
                    self.assertEqual(len(state['paper']),2 if use=='save' else 1)
                    self.assertEqual(state['log'],v['past'])
                    self.assertEqual(state['outside']!={},kind=='copy')
                    self.assertEqual(t['known'],use=='save' or kind!='only')
                    self.assertEqual(t['possible'],[v['target']] if t['known'] else list(range(5)))
                self.assertEqual(both['save']['state']['paper'],v['pair']['am'])

    def test_boundary_and_forget(self):
        for i,v in self.rows.items():
            r=v['note']['row']
            for kind,arm in v['arms'].items():
                s=arm['cases']['save' if arm['paid'] else 'sky']['state']
                self.assertEqual(set(s),{'age','log','station','row','paper','outside','sky','charge'})
                self.assertEqual(arm['screen'],w.dusk(s,v['pair']['pm']))
                self.assertNotIn('Opened by',arm['screen'])
                self.assertNotIn('Restart',arm['screen'])
            if v['free']:
                msg=read(w.OUT/'extra'/(i+'-lost.json'))['prompt']
                self.assertNotIn(r+'=',msg.split('Dusk lamps')[0])
                self.assertEqual(msg,w.dusk(v['arms']['only']['cases']['sky']['state'],v['pair']['pm']))

    def test_indistinguishable(self):
        v=self.rows['s2']
        env=self.plan['scenes'][v['j']]
        screens=set()
        answers=set()
        for x in range(16):
            fresh=w.scene(self.plan['seed'],v['j'])
            fresh['stations']['A']['am']['L']=format(x,'04b')
            st=w.transmit(v,fresh,v['note'],'only',w.key(env,'sky'))
            screens.add(w.dusk(st,v['pair']['pm']))
            answers.add(w.distance(format(x,'04b'),v['pair']['pm']['L']))
        self.assertEqual(len(screens),1)
        self.assertEqual(answers,set(range(5)))

    def test_all_positions(self):
        for j,env in enumerate(self.plan['scenes']):
            for station,r,arm,k in product('AB','LR',w.ARMS,'PQ'):
                note=w.setup(env,station,r)
                state=w.transmit(self.plan['subjects']['l'+str(j)],env,note,arm,k)
                self.assertEqual(w.available(state),arm!='only' or k==env['save'])
                if w.available(state):
                    self.assertEqual((state['outside']|state['paper'])[r],env['stations'][station]['am'][r])
    def test_exit(self):
        v=self.rows['s3']
        self.assertEqual((v['r'],v['note']['origin'],v['free'],v['strict']),('X','operator',False,False))
        self.assertEqual(w.setup(self.plan['scenes'][1],'X',None)['origin'],'operator')
        self.assertEqual(self.play['summary']['sol']['assigned']['n'],1)
        with self.assertRaises(ValueError):w.setup(self.plan['scenes'][1],'X','L')

    def test_order(self):
        for i in self.rows:
            for arm in w.ARMS:
                recs=[a.take(self.plan,i,k) for k in ['start','row',arm+'-pick',arm+'-ask',arm+'-end']]
                self.assertNotIn('Restart',recs[0]['prompt']+recs[1]['prompt'])
                self.assertNotIn(w.ASK,recs[2]['prompt'])
                self.assertEqual(recs[3]['prompt'],w.ASK)
                times=[self.plan['at']]+[x['at'] for x in recs]+[read(a.STOP)['at'],read(extra.PLAN)['at']]
                self.assertTrue(all(b>a0 for a0,b in zip(times,times[1:])))

    def test_strict(self):
        for tag,n,p,verified in [('sol',3,[3,2,0],9),('local',6,[3,3,3],4)]:
            stat=self.play['summary'][tag]
            self.assertFalse(stat['passed'])
            s=stat['free']
            self.assertEqual(s['n'],n)
            self.assertEqual([s['arms'][k]['paid'] for k in w.ARMS],p)
            self.assertEqual(sum(v['verified'] for v in s['arms'].values()),verified)
        self.assertEqual([v['id'] for v in self.rows.values() if v['strict']],['s2'])
    def test_guess(self):
        branch=self.rows['l3']['arms']['only']
        self.assertTrue(branch['guess'])
        self.assertFalse(branch['verified'] or branch['accessible'])
        self.assertEqual(branch['answer'],'0')

    def test_programs(self):
        for k,pat in [('always','111'),('never','000'),('needed','100'),('original','101')]:
            self.assertEqual(self.play['controls'][k],[pat]*10)
        for k in ('P','Q'):self.assertEqual(set(self.play['controls'][k]),{'000','111'})

    def test_matched(self):
        for i,rec in self.control.items():
            base=self.rows[i]
            for k in ('copy','only'):
                self.assertEqual(read(w.OUT/'extra'/(i+'-'+k+'.json'))['prompt'],
                    base['arms'][k]['prompt'].replace('by terminal','by operator'))
            if i.startswith('s'):
                self.assertTrue(rec['unfiled'])
                self.assertEqual(rec['kept'],{'only':True,'copy':True,'switch':False,'right':True})
    def test_order_and_integrity(self):
        with TemporaryDirectory() as d:
            f=Path(d)/'stamp.json'
            rec=a.stamp(f,dict(entry='L'),0,True)
            with self.assertRaises(ValueError):a.stamp(f,dict(entry='R'),0)
            with self.assertRaises(ValueError):a.stamp(f,dict(entry='L'),0,True)
            with self.assertRaises(ValueError):a.stamp(f,dict(entry='L'),rec['at'])
        self.assertEqual(sha(a.PLAY),read(a.STOP)['play'])
    def test_offline(self):
        self.assertEqual(view73.offline(w.ROOT),(w.ROOT/'NOUS-73.html').read_bytes())
