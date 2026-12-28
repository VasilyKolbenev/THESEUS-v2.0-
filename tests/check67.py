import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from itertools import product
from nous import cedar67 as run, device67 as hw, invent67 as mind, view67, formula67, fair67
from nous.life65 import read,sha,digest
import verify67

class Cedar67(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=run.replay()
        cls.rows=cls.data['rows']

    def test_inheritance(self):
        ck=run.origin()
        self.assertEqual(self.rows[0]['parent'],ck['parent'])
        self.assertEqual(self.rows[0]['prior'],digest(mind.migrate(ck['state'])))
        self.assertEqual(self.rows[0]['i'],361)
        self.assertEqual(self.rows[-1]['i'],472)
        self.assertEqual(self.rows[-1]['state'],digest(read(run.snapshot(472))['state']))
        self.assertEqual(sha(run.frame(376)),read(run.LOCK)['parent'])
        self.assertEqual(self.rows[16]['parent'],sha(run.LOCK))
        for a,b in zip(self.rows,self.rows[1:]):
            if a['i']!=376:self.assertEqual(a['state'],b['prior'])
        ck=read(run.snapshot(472))['state']
        self.assertEqual(ck['settled'],471)
        self.assertEqual(ck['queue']['tick'],472)
        self.assertAlmostEqual(ck['credits'],3733.2)
        self.assertEqual(ck['lab']['route']['word'],'1110')

    def test_blind_inputs(self):
        for k in mind.MODELS:
            for j in range(5):
                c=read(run.inputfile(k,j))
                self.assertNotIn('depth',c['prompt'])
                self.assertNotIn('seed',c['prompt'])
                if j<4:self.assertNotIn('1100330',c['prompt'])
                self.assertLess(c['at'],read(run.resultfile(k,j))['at'])
                self.assertLess(c['at'],read(run.LOCK)['at'])
        self.assertEqual(len(set(read(run.inputfile(k,0))['prompt'] for k in mind.MODELS)),1)
        self.assertFalse(mind.request(mind.migrate(run.origin()['state'])))
        self.assertTrue(mind.request(read(run.snapshot(376))['state']))

    def test_controls(self):
        self.assertEqual(self.data['summary']['criteria'],dict(invention=True,forecast=False,useful=True,transfer=False,economics=True))
        self.assertEqual([x['hits'] for x in self.data['summary']['controls']['by_size']],[0,0,0,27,243,1485])
        self.assertTrue(all(x['stable']==0 for x in self.data['summary']['controls']['by_size']))
        for g in self.data['summary']['groups']:
            for key in ['passive','yoked','old']:self.assertEqual(g['results'][key]['both'],0)
        self.assertEqual([g['results']['actual']['both'] for g in self.data['summary']['groups']],[0,32,0])
        self.assertEqual(hw.pair('1110'),['1113','1112'])
        self.assertEqual(hw.pair('1110',3),['1113','1113'])

    def test_timing(self):
        for r in self.rows[16:]:
            p=r['policy']['main']
            if p['word']:
                self.assertEqual(p['word'],'1110')
                self.assertEqual(r['actual']['fee'],.24)
            else:self.assertFalse(r['policy']['public']['alert'])
            for k in '01':
                o=r['paired'][k]['actual']
                self.assertEqual(o['station'],mind.choose(p,o['reply'])[0])
        self.assertEqual(mind.choose(dict(x=2,y=3,expect=['1','3'],word='1'),'2'),(3,'?'))

    def test_transport(self):
        for w in ['1;2','00100a','0123012','1\n','X','']:
            self.assertFalse(mind.valid('h',w,w,w))
        self.assertFalse(mind.valid('h','001','1','1'))
        self.assertTrue(mind.valid('h','-','-','-'))
        with self.assertRaises(ValueError):run.history('sol',['x','1','1','1'],0)
        with self.assertRaises(ValueError):run.history('../other')
        for s in ['p.__class__','sum([8 for i in p])','2**90','1//0','p[100]','open(p)','(lambda: 1)()','[0]*10000000']:
            self.assertEqual(formula67.machine(s)('1'),'?')
        self.assertEqual(formula67.machine('sum(p)%4')('311'),'301')

    def test_side_experiments(self):
        fair67.b.verify()
        fair67.audit.run()
        corrected=fair67.run()['scores']
        self.assertEqual(corrected['sol']['short']['got'],266)
        self.assertEqual(corrected['terra']['pred'],['2222','2222'])
        z=verify67.compute()
        self.assertEqual((z['before']['both'],z['after']['both']),(38,33))
        self.assertFalse(z['better'])

    def test_projection(self):
        self.assertEqual(view67.offline(run.ROOT),(run.ROOT/'NOUS-67.html').read_bytes())
        with TemporaryDirectory() as t:
            path=Path(t)
            self.assertTrue(view67.extend(2,base=path).is_file())
            row=read(path/'tick-00000473.json')
            self.assertEqual(row['parent'],sha(run.frame(472)))
            self.assertTrue(view67.extend(1,base=path).is_file())
            (path/'tick-00000473.json').write_text('{}')
            with self.assertRaises(ValueError):view67.extend(1,base=path)
            with self.assertRaises(ValueError):view67.extend(-1,base=path)
