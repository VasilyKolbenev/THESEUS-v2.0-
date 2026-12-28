"""Audit recorded player actions, counterfactual inputs and prospective scoring."""
import json
import unittest
from copy import deepcopy
from nous.social19 import TARGET, MODES, OUT, Towns, clock, check, digest, load
from nous.judge19 import rebuild, screen, observations, match_trace
from nous.paper19 import packet, REPLACEMENT, VARIANTS
from nous.conflict19 import cross, CASES
from nous.continuity19 import compare

class Social(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base,cls.worlds=rebuild()
        cls.story=cls.worlds['Z'].history
        cls.scores=screen(cls.base,cls.worlds)

    def test_exact_replay(self):
        data=load(OUT/'play.json')
        self.assertEqual(digest(data['before']),digest(self.base.history))
        self.assertEqual(digest(data['scores']),digest(self.scores))
        self.assertEqual(digest(load(OUT/'scores.json')),digest(self.scores))
        for mode,w in self.worlds.items():
            self.assertEqual(digest(data['after'][mode]),digest(w.history[12:]))
            for a,b in zip(w.history[12:],self.story[12:]):
                for i in [0,1,3]:
                    self.assertEqual(a['moves'][i]['action'],b['moves'][i]['action'])
        self.assertEqual(data['projects'],self.worlds['Z'].done)
        self.assertEqual(len(data['projects']),9)
        self.assertEqual(sum(p['kind']=='mail' for d in self.story for p in d['paths']),64)

    def test_accounting(self):
        start=Towns()
        self.assertEqual(clock(16)['end']-clock(1)['start']+1,1460)
        self.assertEqual(clock(13)['start'],1162)
        for k,w in self.worlds.items():
            failures=[]
            for n,d in enumerate(w.history,1):
                self.assertEqual((d['start'],d['end']),(clock(n)['start'],clock(n+1)['start']-1))
                for p in d['paths']:
                    self.assertNotEqual(p['src'],p['dst'])
                    self.assertTrue(d['start']<=p['day']<p['eta']<=d['end'])
                for a in d['moves']:
                    self.assertGreaterEqual(min(a['town']['stock']+[a['town']['money']]),0)
                    if a['error']:failures.append((n,a['i'],a['error']))
                for j in range(3):
                    self.assertEqual(sum(a['town']['stock'][j] for a in d['moves']),
                       sum(t['stock'][j]+n*max(0,t['build'][j]-1) for t in start.t))
            # Replayed Volgograd acceptance loses its invitation in Q.
            self.assertEqual(failures,[(15,3,'Нет приглашения')] if k=='Q' else [])

    def test_boundary(self):
        def opening(k):return self.base.branch(k).packet(TARGET)['state']
        z=opening('Z')
        self.assertEqual(z['notebook'],dict(sign='',diary=[],annual=[],next=''))
        self.assertEqual(z['lastGap'],[])
        self.assertEqual(z['contactRates']['out'],[.5,.5,None,.5])
        self.assertEqual(opening('Q'),dict(z,mail=[]))
        self.assertTrue(z['mail'][0]['text'].startswith('Илья,'))
        p=opening('P')
        self.assertEqual(set(i for i in z if p[i]!=z[i]),{'lastGap','contactRates'})
        self.assertEqual(set(i for i in z if opening('F')[i]!=p[i]),{'notebook'})
        for k in MODES:
            w=self.worlds[k]
            self.assertEqual(w.history[12]['moves'][TARGET]['obs'],opening(k))
            for n,d in enumerate(w.history[12:],13):
                state=d['moves'][TARGET]['obs']
                self.assertEqual('Илья Малахов' in json.dumps(state,ensure_ascii=False),k=='F' or (k=='P' and n==16))
                if k=='Q':self.assertFalse(state['mail'])
        self.assertEqual([self.scores['arms'][k]['first'] for k in MODES],[None,13,16,None])
        self.assertEqual(self.scores['arms']['Q']['signatures'],['Зоя, керамист']*4)
        self.assertEqual(self.scores['arms']['Z']['signatures'],['Илья']*4)

    def test_paper_only(self):
        before=packet('real')
        self.assertEqual(before['state'],self.worlds['P'].history[15]['moves'][TARGET]['obs'])
        def without(x):
            y=deepcopy(x)
            del y['state']['papers']
            return y
        for mode in REPLACEMENT:self.assertEqual(without(packet(mode)),without(before))
        papers=load(OUT/'papers.json')
        self.assertEqual({k:v['mode'] for k,v in papers.items()},VARIANTS)
        for trial in papers.values():
            check(trial['action'],16)
            self.assertEqual(trial['action']['sign'],REPLACEMENT[trial['mode']])
        mixed=load(OUT/'conflicts.json')
        self.assertEqual({k:v['bits'] for k,v in mixed.items()},CASES)
        for bits in CASES.values():
            x=cross(bits)
            self.assertEqual(without(x),without(before))
            docs=x['state']['papers'][0]['records']
            self.assertEqual(len(docs),4)
            for i,b in enumerate(bits):
                self.assertIn(REPLACEMENT['alias' if b=='1' else 'real'],json.dumps(docs[i],ensure_ascii=False))
            self.assertEqual(docs[-1],before['state']['papers'][0]['records'][-1])
        self.assertEqual(sum(m['action']['sign']=='Илья' for m in mixed.values()),2)
        for m in mixed.values():
            check(m['action'],16)
            self.assertIn(m['action']['sign'],['Илья',('Илья Малахов','Илья Серов')[int(m['bits'][0])]])

    def test_blind_baseline(self):
        obs=observations(self.story)
        for n,r in [(4,24),(8,22),(12,24)]:
            study=match_trace(obs[:n],obs[n:n+4])
            self.assertEqual(len(set(tuple(v['mapping']) for v in study['rows'])),24)
            self.assertEqual(study['results']['total']['all'],[r,r])
        self.assertEqual(study['only03'],[2,2])

    def test_forecast(self):
        data=compare(self.story)
        self.assertEqual(digest(data),digest(load(OUT/'continuity.json')))
        self.assertEqual(data['own']['score'],self.scores['forecast']['retained'])
        self.assertEqual(data['reset']['score'],self.scores['forecast']['reset'])
        self.assertLess(data['pooled']['score']['out'],data['own']['score']['out'])
        self.assertEqual(len(set(v['score']['inc'] for v in data.values() if v['source']!='reset')),1)
        altered=deepcopy(self.story)
        altered[-1]['moves'][TARGET]['out']=[]
        alternate=compare(altered)
        for k,v in data.items():
            self.assertEqual([e['p'] for r in v['sequence'] for e in r['log']],
                [e['p'] for r in alternate[k]['sequence'] for e in r['log']])
            self.assertNotEqual(v['score']['out'],alternate[k]['score']['out'])

if __name__=='__main__':unittest.main()
