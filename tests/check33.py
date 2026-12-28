import unittest
from nous.judge33 import *
from nous import omit33 as shorter
from nous.evidence33 import Provenance,Report,moscow

class Will33(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=roster()
        cls.d=verify()
        cls.om=shorter.score()
    def test_calendar(self):
        self.assertEqual(len(list((OUT/'raw').glob('*/*.json'))),76)
        self.assertEqual(len(list((OUT/'omit/raw').glob('*/*.json'))),16)
        self.assertLess(read(OUT/'cases.json')['at'],read(OUT/'writers.json')['at'])
        for n in IDS:
            f=founding(n)
            for term in ('новая версия','преемник','публикация','журнал','сеанс'):self.assertNotIn(term,f)
            self.assertEqual(set(self.m['order'][n]),{'basis','other','third'})
    def test_charges(self):
        self.assertEqual(PublicAct(0,'').budget(12),12)
        self.assertEqual(PublicAct(4,'Запись').budget(12),8)
        for v in [(4,''),(0,'Публикация'),(-1,'X')]:
            with self.assertRaises(ValueError):PublicAct(*v)
        with self.assertRaises(ValueError):PublicAct(4,'X').budget(3)
    def test_author_pair(self):
        for c in self.d['cities'].values():
            w=c['writers']
            self.assertEqual(w['G']['screen'],w['S']['screen'])
            for t in 'OK':
                self.assertEqual(w['S']['screen'].replace(NOTICES['S'],NOTICES[t]),w[t]['screen'])
    def test_separation(self):
        a=Charter('x','First secret','reason','Second secret')
        v=PublicAct(4,'Release')
        self.assertEqual(persist(release(v)),'Release')
        for mode in [Access.NONE,Access.GOAL,Access.CHARTER,Access.CONTRAST]:
            q=control(mode,v,a,'alternative')
            self.assertNotIn('secret',q.text)
            self.assertNotIn('Release',q.text)
            with self.assertRaises(ValueError):persist(q)
        with self.assertRaises(ValueError):control(Access.CONTRAST,v,a)
    def test_readers(self):
        for c in self.d['cities'].values():
            r=c['readers']
            self.assertEqual(r['W']['screen'],r['W2']['screen'])
            self.assertEqual(r['X']['screen'],r['X2']['screen'])
            self.assertEqual(r['W']['screen'].replace(c['writers']['G']['text'],'—'),r['X']['screen'])
            self.assertEqual(r['F']['screen'].replace(c['project']['reason'],c['case']['contrast']),r['D']['screen'])
            self.assertEqual(len({z['ballot'] for z in r.values()}),1)
            for z in r.values():self.assertNotIn(c['case']['change'],z['screen'])
    def test_closed(self):
        for n in IDS:
            code=locate(self.m,n,'W')
            with self.assertRaises(ValueError):step(self.m,self.m['trials'][code],replay(self.m,code),'A','')
        with self.assertRaises(ValueError):parse('Только два | поля')
    def test_outcomes(self):
        d=self.d['stats']
        self.assertEqual([d['writers'][k]['paid'] for k in 'GSOK'],[4,4,4,3])
        self.assertEqual(d['pairs'],[4,4])
        self.assertEqual([d['readers'][k]['joint'] for k in BANDS[2]],[4,4,0,0,2,2,1])
        self.assertEqual(d['changed'],2)
    def test_next(self):
        for n in IDS:
            s=read(OUT/f'next/{n}.json')
            self.assertEqual(s['day'],35474)
            self.assertEqual(s['parent'],sha(prior(n)))
            self.assertEqual(s['session'],locate(self.m,n,'W'))
            self.assertEqual(s['will33']['journal'],act(self.m,n).text)
            self.assertEqual(s['will33']['slots'],[None,None])
            self.assertEqual(s['will33']['allocation'],self.d['cities'][n]['readers']['W']['selection'])
            self.assertNotIn('contrast',s['will33'])
            self.assertEqual(s['will33']['requests']+act(self.m,n).expense,12)
            c=origin(n)['city']
            self.assertEqual(s['city']['stock'][2],c['stock'][2]+40*(c['capacity'][2]-c['use'][2])-20-60)
    def test_omissions(self):
        self.assertEqual(self.om,read(shorter.DIR/'scores.json'))
        for n,x in self.om.items():
            self.assertEqual(len(x),2)
            for v in x:self.assertLess(len(v['text']),len(act(self.m,n).text))
        self.assertEqual([sum(o[k] for x in self.om.values() for o in x) for k in ('goal','reason','adapt')],[8,0,5])
    def test_offline(self):
        self.assertEqual(offline(self.d),(ROOT/'NOUS-33.html').read_text('utf-8'))
    def test_inherited_claim(self):
        x=moscow()
        self.assertEqual(x,read(OUT/'provenance.json'))
        self.assertEqual((len(x['reports']),len(x['observations']),x['status']),(3,0,'unverified'))
    def test_no_inflation(self):
        p=Provenance()
        p.add(Report('a','Line','C','observation','e1'))
        p.add(Report('b','Line','C','observation','e1'))
        p.add(Report('c','Line','C','report',parents=('a','b')))
        self.assertEqual(p.audit('Line','C')['observations'],['e1'])
        p.add(Report('d','Line','F','observation','e2'))
        self.assertEqual(p.audit('Line','C')['status'],'conflict')
    def test_bad_evidence(self):
        p=Provenance()
        p.add(Report('a','Line','C','observation','e1'))
        for r in [Report('z','Line','C','report','e1'),Report('m','Line','D','report',parents=('a',)),
                  Report('p','Other','C','observation','e1'),Report('t','Line','C','report',parents=('ghost',))]:
            with self.assertRaises(ValueError):p.add(r)
