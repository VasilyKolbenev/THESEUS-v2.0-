import unittest

from nous.judge22 import build, raw, OUT, load, assign, initial, govern, copy, series, GROUPS, ROUTES


class Inheritance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=build()

    def test_archive(self):
        self.assertEqual(self.data,load(OUT/'play.json'))
        self.assertEqual(self.data['stats'],load(OUT/'scores.json'))
        self.assertEqual(sum(len(raw(i,k)) for i in range(4) for k in GROUPS),64)
        self.assertEqual(len(list((OUT/'raw').glob('*/a*.json'))),64)
        for i,c in enumerate(self.data['cities']):
            state=load(OUT/'year12'/f'{i+1}.json')
            nxt=load(OUT/'next'/f'{i+1}.json')
            self.assertEqual(nxt['year12'],state)
            self.assertEqual(nxt['observed'],c['tests'][c['selection']])
            j=(i+1)%4
            s=initial(i,c['source'])
            peer=initial(j,self.data['cities'][j]['source'])
            self.assertEqual(govern(assign(s,c['selection'],peer)),state)

    def test_integrity(self):
        for i,c in enumerate(self.data['cities']):
            s=initial(i,c['source'])
            j=(i+1)%4
            partner=initial(j,self.data['cities'][j]['source'])
            base=copy(s)
            self.assertIs(s,assign(s,'stay',partner))
            twin=assign(s,'twin',partner)
            self.assertIsNot(s,twin)
            self.assertEqual(twin,s)
            twin['governor']['logs'][0]['new']['chosen'].clear()
            self.assertEqual(base,s)
            branches={k:govern(assign(copy(s),k,partner)) for k in ROUTES}
            self.assertEqual(branches['stay'],branches['twin'])
            for v in branches.values():
                self.assertEqual(v['public'],branches['stay']['public'])
                self.assertEqual(v['public']['day'],5906)
                self.assertEqual(sum(x['served'] for x in v['public']['year12']),96)
                with self.assertRaises(ValueError):govern(v)
            self.assertIsNone(branches['retire']['governor'])
            self.assertEqual(len(branches['join']['governor']['logs']),2)
            self.assertEqual(branches['blank']['governor']['logs'],[])
            self.assertNotEqual(c['city']['model'],branches['transfer']['governor']['engine'])
            self.assertEqual(s,base)

    def test_isolation(self):
        for i in range(4):
            real=series(i,'real')[0]
            cross=series(i,'cross')[0]
            self.assertNotEqual(real,cross)
            a,b=cross['personal']
            self.assertNotEqual(a['chosen'],b['chosen'])
            a['author'],b['author']=b['author'],a['author']
            self.assertEqual(real,cross)
            twin=series(i,'twin')[0]
            transfer=series(i,'transfer')[0]
            transfer['city']['model']=twin['city']['model']
            self.assertEqual(twin,transfer)
            self.assertEqual(len(twin['personal']),1)
            twin['personal']=[]
            self.assertEqual(twin,series(i,'blank')[0])
            self.assertEqual(real['options'],twin['options'])
            for a,b in zip(series(i,'advisor'),series(i,'self')):
                self.assertNotEqual(a.pop('rules'),b.pop('rules'))
                self.assertEqual(a,b)

    def test_votes(self):
        paired=0
        for c in self.data['cities']:
            for a,b in zip(c['price']['self'],c['price']['advisor']):
                self.assertEqual(a['ballots'],b['ballots'])
                paired+=len(a['ballots'])
                for vote in a['ballots'].values():
                    self.assertEqual(vote['sum'],96+vote['extra'])
                    self.assertEqual(vote['vote']=='=',vote['primary'] is None)
        self.assertEqual(paired,32)
        self.assertEqual(self.data['stats']['mixed']['switched'],4)
        self.assertEqual(self.data['stats']['motifs']['blank'],dict(exact=1,positions=7))
