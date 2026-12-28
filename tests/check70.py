import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import audit70,voice70
from nous import field70 as f,future70 as u,ballot70 as b,view70
from nous.life65 import read,sha,digest

class Cedar70(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan,cls.mods,cls.trial,cls.deck,cls.lock=u.locked()
        cls.play=read(f.OUT/'play.json')
        cls.stop=read(f.STOP)
        cls.audit=audit70.report()

    def test_blind_inputs(self):
        self.assertEqual(voice70.brief('h7'),voice70.brief('k2'))
        self.assertTrue(voice70.brief('n4').endswith('(none)'))
        self.assertEqual(len(f.past_records()),160)
        for a,bp in zip(f.past_records(),f.origin()['state']['monitor']['history']):
            self.assertEqual(a,bp[:2]+bp[3:])
        self.assertNotIn('Кедр',voice70.brief('h7'))

    def test_access(self):
        calls=[]
        def see(*args):
            calls.append(args)
            return 3
        c=f.script(1,1)[0]
        self.assertEqual(f.run(see,0,[c])[0]['stock'],6)
        c['depth']=5-c['depth']
        f.run(see,0,[c])
        self.assertEqual(calls[0],calls[1])
        self.assertEqual(calls[0],(0,tuple(c['panel']),(),(),8,32,1))
        self.assertEqual(b.KEYS, list(f.board(f.run(see,0,[c]))))
    def test_resets(self):
        m=f.begin(f.past_records())
        for j in range(35):
            f.update(m,dict(x=[0,0,0,1],action=2,left=4,reset=False),j,-1)
        self.assertEqual(len(m['p']),32)
        self.assertEqual(len(m['h']),160)
        intent=f.intent(lambda k,x,h,p,*args:2 if not h and p else 0,0,m,dict(panel=[1]*4,reset=True),129)
        f.update(m,intent,1,-1)
        self.assertEqual((len(m['h']),len(m['p']),m['left']),(1,32,10))
        self.assertEqual(m['p'][0][2],4)
    def test_skip(self):
        rows=f.run(lambda *a:3,0,f.script(1,33))
        self.assertEqual([r['action'] for r in rows],[3]*4+[0]*28+[3])
        self.assertEqual(f.result(rows)['skipped'],28)
        self.assertTrue(all(r['action']==0 for r in f.run(None,None,f.script(3,8))))
    def test_no_forced_choice(self):
        self.assertFalse(u.wins([{'rank':[1]},{'rank':[2]}],0))
        self.assertFalse(u.wins([{'rank':[1]},{'rank':[1]}],0))
        self.assertFalse(u.wins([],None))
        self.assertEqual(b.sign([2],[2]),'E')
        self.assertEqual(b.sign([2,0],[1,10]),'L')
        self.assertEqual(b.sign([1],[2]),'R')
    def test_parent(self):
        self.assertEqual(sha(f.OUT/'play.json'),self.stop['play'])
        self.assertEqual(self.stop['end'],14552)
        self.assertEqual(sha(f.STOP),self.audit['parent'])
        self.assertLess(self.lock['at'],self.stop['at'])
        self.assertLess(self.stop['at'],self.audit['at'])
        self.assertEqual(self.lock['parent'],f.origin()['parent'])
    def test_log(self):
        prev=self.lock['parent']
        for t in range(1249,1761):
            p=read(u.before(t))
            row=read(u.frame(t))
            self.assertEqual(p['parent'],prev)
            self.assertEqual(p,row['plan'])
            self.assertEqual(len(row['items']),8)
            self.assertEqual(row['outcome']['errors'],sum(it['hit']<8 for it in row['items']))
            self.assertFalse({'depth','net','errors','bench'} & set(p['intent']))
            prev=sha(u.frame(t))
            if t%32==0:
                age=p['first']+7
                self.assertEqual(self.stop['snapshots'][str(age)],sha(u.snapshot(age)))
                self.assertEqual(digest(read(u.snapshot(age))['state']),row['state'])
        self.assertEqual(prev,self.stop['head'])
    def test_controls(self):
        players=self.play['players']
        self.assertEqual([p['other'] for p in players.values()],[5,12,1])
        self.assertEqual([p['changed'] for p in players.values()],[0,8,0])
        self.assertEqual([p['versus'] for p in players.values()],[0,194,0])
        self.assertEqual([p['answers']['right'] for p in players.values()],[12]*3)
        self.assertEqual([p['passed'] for p in players.values()],[True]*3)
        self.assertEqual([p['lifeWin'] for p in players.values()],[False,True,False])
        self.assertEqual(self.deck[7]['targets'],dict(h7='L',k2='L',n4='R'))
        self.assertEqual(players['h7']['answers']['reverse'],0)
    def test_audit(self):
        deck=self.audit['deck']
        self.assertEqual(len({d['block'] for d in deck}),12)
        self.assertEqual(sum(r['conflict'] for r in deck),6)
        self.assertEqual(sum(r['conflict'] and r['L']['card']['misses']!=r['R']['card']['misses'] for r in deck),2)
        for i in f.IDS:
            p=self.audit['participants'][i]
            self.assertEqual(p['conflicts'],p['preferred'])
            self.assertEqual(p['response']['nominate'],'1')
    def test_continuation(self):
        with TemporaryDirectory() as d:
            folder=Path(d)
            first=view70.extend(base=folder)
            self.assertEqual(first.name,'view-14560.html')
            second=view70.extend(base=folder)
            self.assertEqual(second.name,'view-14568.html')
            self.assertEqual(read(folder/'batch-00001761.json')['plan']['parent'],self.stop['head'])
            self.assertTrue(first.is_file())
            (folder/'batch-00001762.json').write_text('{}')
            with self.assertRaises(ValueError):view70.extend(base=folder)
        self.assertEqual(read(u.snapshot(14552))['state']['identity']['version'],0)
        self.assertEqual(view70.prepare()[2]['identity']['version'],1)
    def test_offline(self):
        self.assertEqual(view70.offline(f.ROOT),(f.ROOT/'NOUS-70.html').read_bytes())
