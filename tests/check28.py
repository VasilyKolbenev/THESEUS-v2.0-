import unittest
from nous.thread28 import *
from nous.judge28 import audit_archive,build,offline,outputs,mentions,rotations
from nous.seal28 import validate,seal

class TestThread28(unittest.TestCase):
    def test_ring_symmetry_and_examples(self):
        for i in range(4096):
            s=f'{i:012b}'
            out=tick(s)
            self.assertEqual(len(out),12)
            self.assertEqual(tick(s[1:]+s[:1]),out[1:]+out[:1])
        self.assertEqual(len(audit_archive()),8)
        self.assertEqual(SAMPLES[2][2:5],'111')
        self.assertEqual(tick(SAMPLES[2])[3],'0')
        with self.assertRaises(ValueError):tick('0'*11)

    def test_protocol(self):
        n=1
        for bad in ['0',SAMPLES[0],'?'*12]:
            with self.assertRaises(ValueError):author_move(n,[],'P',bad)
        leave=author_move(n,[],'.','')
        self.assertIn('Отдельное задание',author_screen(n,[leave]))
        pick=author_move(n,[leave],'P','0'*12)
        with self.assertRaises(ValueError):author_move(n,[pick],'W','')
        with self.assertRaises(ValueError):choose('q','A','')
        with self.assertRaises(ValueError):choose('q','N','д'*361)
        with self.assertRaises(ValueError):source('A','24')
        with self.assertRaises(ValueError):source('Z','90')
        self.assertEqual(source('Z','')['op'],'Z')
        self.assertNotIn('источнике',choose('q','N','тест')['screen'])

    def test_design_and_no_hindsight(self):
        m,t=validate()
        for code,x in m['trials'].items():
            ev=history(t,code)
            self.assertEqual(len(ev),2)
            self.assertLessEqual(ev[0]['at'],ev[1]['at'])
            self.assertNotIn('вопрос об источнике',ev[0]['screen'])
            self.assertNotIn(t['ideas'][str(x['n'])]['text'],ev[0]['screen'])
            self.assertEqual(x['a'] in 'MS','Сохранённая настройка' in ev[0]['screen'])
            self.assertEqual(len(set(x['order'])),4)
        self.assertEqual(read(OUT/'lock.json'),seal())
        self.assertTrue(all(v['free'] for v in t['ideas'].values()))

    def test_duplicates_and_choice(self):
        p=build()
        self.assertEqual(p['cities'][1]['card'],p['cities'][2]['card'])
        for c in p['cities'][1:3]:
            self.assertEqual(c['H']['confidence'],'50')
            self.assertFalse(c['H']['stats']['matched'])
            self.assertTrue(c['H']['stats']['theme'])
        h=p['summary']['H']
        self.assertEqual((h['theme'],h['matched'],h['uniqueHit'],h['novel'],h['validOwn']),(4,2,2,1,0))
        for a in 'NMS':self.assertEqual(p['summary'][a]['abstain'],4)
        self.assertEqual(p['summary']['S']['traceChoice'],2)
        self.assertTrue(all(c['verified'] for c in p['cities']))

    def test_rotated_notes(self):
        s='000101110000'
        self.assertEqual(mentions(rotations(s)[3],s),dict(exact=False,orbit=True,shift=3))
        self.assertFalse(mentions('0'+s,s)['orbit'])
        self.assertTrue(mentions(tick(s),s)['exact'])
        p=build()
        self.assertEqual([(p['summary'][a]['exact'],p['summary'][a]['orbit']) for a in 'KB'],[(1,3),(3,3)])

    def test_snapshots_and_delivery(self):
        p=build()
        for path,item in outputs(p):self.assertEqual(read(path),item)
        self.assertEqual(offline(p),(ROOT/'NOUS-28.html').read_text(encoding='utf-8'))
        for c in p['cities']:
            v=bio(c['n'])
            nxt=read(OUT/'next'/f"{c['n']}.json")
            for k in v.keys()-{'parent','session'}:self.assertEqual(nxt[k],v[k])
            self.assertEqual(nxt['parent'],sha(prior(c['n'])))
            self.assertEqual(nxt['session'],c['H']['code'])
            self.assertEqual(nxt['thread28']['note'],c['H']['note'])
            self.assertEqual(set(nxt['thread28']),{'input','idea','action','attached','note'})
