"""Reproduce the observed run, test packet isolation, outcomes and accounting."""
from copy import deepcopy
import unittest
from nous.judge18 import evaluate
from nous.life18 import *
from nous.extra18 import EXTRA

class Checks(unittest.TestCase):
    def setUp(self):
        self.s=baseline()
        self.a=load(OUT/'choices.json')

    def test_history(self):
        self.assertEqual(self.s.w.stock,[[8,14,11],[12,10,23],[9,12,26],[24,19,13]])
        self.assertEqual(self.s.w.round,10)
        before=digest(self.s.days)
        report=evaluate(self.s,self.a)
        self.assertEqual(before,digest(self.s.days))
        self.assertEqual(digest(report),digest(load(OUT/'play.json')))
        self.assertEqual(len(report['before']),36)
        self.assertEqual(len(report['after']),8)
        self.assertEqual(len(load(OUT/'index.json'))+len(EXTRA),27)
        self.assertEqual(self.a['C'][2],self.a['D'][2])
        for k,days in report['after'].items():
            self.assertEqual([d['day'] for d in days],list(range(61,67)))
            for d in days:
                self.assertEqual(sum(m['cash'] for m in d['moves']),72)
                self.assertTrue(all(min(m['stock'])>=0 for m in d['moves']))

    def test_packet_control(self):
        for i in PEOPLE:
            own=self.s.packet(i)
            for m in 'RT':
                self.assertEqual(own,self.s.packet(i,m))
            full=deepcopy(own)
            plan=full['state']['memory'].pop('intent')
            self.assertEqual(plan,self.s.intent[i])
            self.assertEqual(full,self.s.packet(i,'I'))
            full['state'].pop('memory')
            self.assertEqual(full,self.s.packet(i,'Z'))
            for m,j in [('D',(i+1)%4),('C',ALT[i])]:
                foreign=self.s.packet(i,m)
                self.assertEqual(foreign['state'].pop('memory'),self.s.packet(j)['state']['memory'])
                self.assertEqual(foreign,full)
            self.assertNotEqual(self.s.intent[ALT[i]][1],i+1)
        self.assertEqual(self.s.packet(2,'C'),self.s.packet(2,'D'))

    def test_transfer(self):
        gifts=[t for d in self.s.days for t in d['receipts'] if t.get('kind')=='G']
        self.assertEqual([(t['src'],t['dst'],t['qty'],t['eta']) for t in gifts],[(2,1,2,58)])
        self.assertEqual(self.s.w.tot['turnover'],54)
        self.assertEqual(self.s.days[56-25]['moves'][1]['town']['relations'][2],0)
        self.assertEqual(self.s.days[58-25]['moves'][1]['town']['relations'][2],1)
        self.assertEqual(self.s.w.tot['delivered'],10)
        for t in self.s.w.trips:self.assertNotEqual(t['src'],t['dst'])

    def test_illegal(self):
        w=deepcopy(self.s)
        w.advance(self.a['D'],'DDDD')
        self.assertFalse(w.days[-1]['moves'][1]['activity']['eventOK'])
        self.assertIsNone(w.days[-1]['moves'][1]['activity']['act'])
        self.assertFalse(any(t['src']==t['dst'] for d in w.days for t in d['cargo']))
        self.assertEqual(w.towns[1]['visits'],0)
        t=deepcopy(self.s)
        t.advance(self.a['T'],'TTTT')
        self.assertIsNone(t.days[-1]['moves'][0]['activity']['act'])
        self.assertEqual(t.towns[0]['build'],self.s.towns[0]['build'])
        v=deepcopy(self.s)
        v.advance(self.a['S'])
        self.assertEqual(v.towns[2]['visits'],1)
        self.assertEqual(v.towns[2]['relations'][1],2)

    def test_scores(self):
        d=evaluate(self.s,self.a)
        for code in MODES+'X':
            late=d['after'][code][0]['moves']
            row=d['summary'][code]
            expected=sum(m['activity']['eventOK'] and m['action']['event']==self.s.intent[i][:2]
                         for i,m in enumerate(late))
            self.assertEqual(row['pair'],expected)
            self.assertEqual(row['keptAct'],sum(m['activity']['act']==self.s.intent[i][2] for i,m in enumerate(late)))
        self.assertEqual([d['summary'][m]['pair'] for m in 'SRTDZICX'],[4,4,4,0,0,1,0,2])

if __name__=='__main__':unittest.main()
