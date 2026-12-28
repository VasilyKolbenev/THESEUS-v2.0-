"""Regression checks for the one persistent life, paired controls, archive and UI export."""
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from collections import Counter
import contextlib
import io
from nous import life65 as lab, noetic5 as brain, island65 as sim, audit65, view65

class CheckNoetic(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=lab.llm()
        cls.rows=cls.data['rows']
        cls.post=audit65.audit()
        cls.p=lab.plan()

    def test_one_life_no_pause(self):
        # Continuous computation without a snapshot reload gives the same state every day.
        s=brain.fresh()
        receipt=None
        parent=lab.sha(lab.PLAN)
        for day in self.rows:
            row,receipt=lab.step(s,day['spec'],receipt,parent,learn=day['i']<=96)
            self.assertEqual(row['state'],day['state'])
            self.assertEqual(row['runs']['intact'],day['runs']['intact'])
            self.assertEqual(day['parent'],parent)
            parent=lab.digest(day)
        self.assertEqual(parent,self.data['head'])
        self.assertEqual((s['age'],s['settled'],s['queue']['tick']),(168,167,168))
        self.assertEqual(s,lab.read(lab.snapshot(168))['state'])

    def test_learning(self):
        self.assertEqual(len(list(brain.tests(6))),63)
        self.assertEqual(self.rows[3]['split'],[0,2])
        self.assertEqual(self.data['twin'],[1,2])
        start=lab.read(lab.snapshot(96))['state']['model']
        for n in (120,144,168):
            self.assertEqual(start,lab.read(lab.snapshot(n))['state']['model'])
        self.assertEqual(sorted(z[3] for z in start['bank']),[24]*4)

    def test_firewall_and_pricing(self):
        for x in self.rows:
            pub,h=x['public'],x['hidden']
            self.assertEqual(set(pub),{'rows','base','alert','read','order'})
            self.assertEqual(pub['alert'],int(x['spec'][1]!='N'))
            for v in x['runs'].values():
                self.assertLessEqual(len(v['checks']),2)
                for k,bit in v['checks']: self.assertEqual(h['cal'][k//2][k%2],bit)
                hits=sum(a==b for a,b in zip(v['moves'],h['truth'],strict=True))
                i=2*v['keep']+1
                archive=int(pub['read'][i]==h['truth'][i])
                self.assertEqual((hits,archive),(v['hit'],v['archive']))
                self.assertAlmostEqual(v['net'],hits+archive-.12*len(v['checks']))
        for prev,next_ in zip(self.rows,self.rows[1:]):
            self.assertEqual(prev['runs']['intact']['archive'],next_['redeemed'])

    def test_unavailable_information(self):
        # Fault and identity cannot be passed to the controller by the trial wrapper.
        pub,h=sim.make(['cross','M',123],'g')
        def cheat(screen,ask):
            self.assertNotIn('owner',screen)
            self.assertNotIn('truth',screen)
            ask(0);ask(1);ask(2)
        with self.assertRaises(AssertionError):sim.trial(cheat,pub,h)
        def read_bad(screen,ask):ask(-1)
        with self.assertRaises(AssertionError):sim.trial(read_bad,pub,h)

    def test_design(self):
        for start in range(0,168,4):
            self.assertEqual(Counter(z['spec'][1] for z in self.rows[start:start+4]),Counter('WMVN'))
        for x in self.rows[96:]:
            r=x['runs']
            self.assertEqual(r['intact'],r['sham'])
            self.assertEqual(r['intact'],r['restore'])
            self.assertEqual(r['graft']['groups'].index(1),x['hidden']['peer'])
            self.assertEqual(r['intact']['groups'].index(1)==x['hidden']['owner'],x['i']<=144)

    def test_scores(self):
        s=self.data['scores']
        self.assertEqual({k for k,v in s['tests'].items() if not v},{'replay','rivals'})
        self.assertFalse(s['strict'])
        g=s['stats']['clean']
        self.assertEqual([g[n]['perfect'] for n in ('intact','cut','graft','simple','nearest')],[48,24,24,48,34])
        self.assertEqual([g[n]['archive'] for n in ('intact','cut','graft')],[48,43,42])
        self.assertEqual([g[n]['tests'] for n in ('intact','simple')],[55,60])
        self.assertEqual([s['stats']['echo']['modes'][k]['perfect'] for k in 'NWVM'],[6,6,0,0])

    def test_takt_147(self):
        z=self.rows[146]
        a=z['runs']['intact']
        self.assertEqual((z['hidden']['owner'],a['keep'],a['groups'].index(1),a['hit'],a['archive']),(1,1,2,5,0))
        self.assertEqual(a['checks'],[[0,0],[4,0]])

    def test_qwen(self):
        self.assertEqual(len(self.data['voice']),48)
        for n in self.p['llm']:
            a,b=[z for z in self.data['voice'] if z['i']==n]
            self.assertEqual(a['prefix'],b['prefix'])
            self.assertEqual(a['score']['checks'],b['score']['checks'])
            self.assertEqual(a['question'],''.join(x for x in b['question'].splitlines(keepends=True) if not x.startswith('Estimated probabilities')))
        self.assertEqual([self.data['qwen'][k]['perfect'] for k in ('reference','raw','assisted')],[20,12,10])

    def test_alternatives(self):
        self.assertEqual(self.post['limit'],[2,3,5,6])
        for k in ('passive','online'):
            self.assertEqual(self.post[k]['transfer']['perfect'],48)
            self.assertEqual(self.post[k]['echo']['perfect'],12)
        self.assertEqual(self.post['online']['echo']['hit'],167)
        self.assertNotEqual([r['used'] for r in self.rows],[r['signal'] for r in self.post['passive']['traces']])

    def test_resume_copy_and_reject_damage(self):
        # No test writes to the original trajectory or to an existing runtime.
        with tempfile.TemporaryDirectory() as folder,contextlib.redirect_stdout(io.StringIO()):
            root=Path(folder)
            with patch.object(lab,'ROOT',root),patch.object(lab,'tracked',return_value=self.p['files']):
                lab.resume(2)
                path=root/'runtime/noetic5'
                a=lab.read(path/'tick-00000169.json')
                self.assertEqual(a['parent'],self.data['head'])
                self.assertEqual(a['redeemed'],self.rows[-1]['runs']['intact']['archive'])
                lab.resume(1)
                b=lab.read(path/'tick-00000171.json')
                self.assertEqual(b['i'],171)
                (path/'tick-00000170.json').write_text('{}',encoding='utf-8')
                with self.assertRaises(ValueError):lab.resume(1)
                self.assertFalse((path/'tick-00000172.json').exists())

    def test_offline(self):
        self.assertEqual((lab.ROOT/'NOUS-65.html').read_bytes(),view65.offline(lab.ROOT))
