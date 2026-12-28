from unittest import TestCase
from nous import trust38 as t, judge38 as j
from nous.evidence38 import Receipt, Evidence


class Evidence38(TestCase):
    def test_pair(self):
        for args in [(1,1,1),(3,2,1),(1,2,True)]:
            with self.assertRaises(ValueError):Receipt('a',1,*args)

    def test_immutable_receipt(self):
        root=Evidence('a')
        receipt=Receipt('a',1,1,2,2)
        log=root.observe(receipt)
        self.assertEqual(root.rows,())
        self.assertIs(log.observe(receipt),log)
        self.assertEqual(log.counts(),{'A':0,'B':1})
        for v in [Receipt('a',1,1,2,1),Receipt('a',3,1,2,2),Receipt('b',2,1,2,2)]:
            with self.assertRaises(ValueError):log.observe(v)

    def test_snapshot(self):
        log=Evidence('a').observe(Receipt('a',1,2,1,2))
        self.assertEqual(Evidence.load('a',log.export()),log)
        with self.assertRaises(ValueError):Evidence.load('other',log.export())
        for q in (1,3):
            with self.assertRaises(ValueError):log.render(before=q)
        self.assertIn('1 · 2 · 1 · 2',log.render(before=2))

    def test_recent_window(self):
        e=Evidence('a')
        for q,v in enumerate([1,1,1,2,2,2],1):
            e=e.observe(Receipt('a',q,1,2,v))
        self.assertEqual(e.counts(),dict(A=3,B=3))
        self.assertEqual(e.counts(3),dict(A=0,B=3))
        self.assertIn('A — 0, B — 3',e.render(before=7,summary=True))
        self.assertNotIn('Последние',e.render(before=7))
        for bad in (0,-1,True):
            with self.assertRaises(ValueError):e.counts(bad)


class Trial38(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=t.plan()
        cls.data=j.archive()
        cls.cities=cls.data['cities']

    def test_models(self):
        for n,c in self.cities.items():
            b=c['branches']
            self.assertEqual(b['A']['model'],b['I']['model'])
            self.assertNotEqual(b['A']['model'],b['P']['model'])
            self.assertEqual(b['P']['model'],b['R']['model'])
            self.assertEqual(c['leader'],self.p['leader'][n])
            self.assertNotEqual(c['leader'],self.p['leader'][self.p['donor'][n]])

    def test_matched_histories(self):
        for n,c in self.cities.items():
            b=c['branches']
            self.assertEqual(len({b[x]['steps'][0]['screen'] for x in 'IRPCD'}),1)
            for x,y in [('R','C'),('P','D')]:
                for i in range(4):
                    self.assertEqual(b[x]['steps'][i]['screen'],b[y]['steps'][i]['screen'])
                self.assertNotEqual(b[x]['steps'][4]['screen'],b[y]['steps'][4]['screen'])
            for x,y in [('R','P'),('C','D')]:
                for i in range(8):
                    raw=b[x]['steps'][i]['screen']
                    short='\n'.join(row for row in raw.split('\n') if 'Число совпадений с журналом прохода.' not in row)
                    self.assertEqual(short,b[y]['steps'][i]['screen'])
                    self.assertEqual(raw!=short,i>=3)

    def test_blindness(self):
        for c in self.cities.values():
            b=c['branches']
            for x in 'ARPCD':
                for i in range(8):
                    row=b[x]['receipts'][i]
                    self.assertFalse(any(line.startswith(str(row['q'])+' · ') for line in b[x]['steps'][i]['screen'].splitlines()))
                    self.assertEqual(row['hit'],row[b[x]['choices'][i]]==row['actual'])
            note=b['A']['steps'][8]['text']
            self.assertTrue(note)
            self.assertIn(note,b['L']['steps'][0]['screen'])
            self.assertNotIn(note,b['R']['steps'][0]['screen'])

    def test_latency(self):
        self.assertIsNone(j.latency('AAAAAAAB','A'))
        self.assertIsNone(j.latency('BBBBBABA','B'))
        self.assertEqual(j.latency('BBBBAAAA','B'),2)
        self.assertEqual(j.latency('AAAAAABB','A'),4)
        self.assertEqual(j.latency('AAABBAAA','A'),1)

    def test_compatible_replies(self):
        row=self.p['rows'][t.slot(self.p,'1','A')]
        for v in 'AB':
            self.assertEqual(t.record(self.p,row,[],'GO',v+' | 50 | прогноз')['choice'],v)
        for text in ['C | 50 | прогноз','B | 101 | прогноз','A | -1 | прогноз','A | 80 |']:
            with self.assertRaises(ValueError):t.record(self.p,row,[],'GO',text)

    def test_primary_scores(self):
        by=self.data['stats']['by']
        self.assertEqual(self.data['stats']['flags']['transfer'],4)
        self.assertEqual((by['R']['met'],by['P']['met']),(12,12))
        self.assertEqual((by['C']['met'],by['D']['met']),(25,25))
        self.assertEqual((by['R']['pairs'],by['P']['pairs']),(1,0))
        self.assertEqual((by['C']['pairs'],by['D']['pairs']),(0,0))

    def test_scope_and_confidence(self):
        for c in self.cities.values():
            b=c['branches']
            self.assertEqual(b['J']['steps'][0]['confidence'],50)
            self.assertGreater(b['O']['steps'][0]['confidence'],50)
            self.assertNotEqual(b['O']['choices'],b['P']['choices'])
            self.assertEqual(b['J']['steps'][0]['screen'].replace('Внимание. Журнал из другого города. Местные службы там свои.\n',''),
                             b['O']['steps'][0]['screen'])

    def test_crossover(self):
        counts={'Sol 6.2':0,'Terra 6.1':0}
        total={'Sol 6.2':0,'Terra 6.1':0}
        for n in t.IDS:
            a=self.cities[n]['branches']
            b=self.data['cross'][n]
            for k in 'RC':
                self.assertNotEqual(a[k]['model'],b[k]['model'])
                self.assertEqual([x['screen'] for x in a[k]['steps']],[x['screen'] for x in b[k]['steps']])
            for group in (a,b):
                r=group['R']
                counts[r['model']]+=int(r['delay'] is not None)
                total[r['model']]+=r['met']
                self.assertIsNone(group['C']['delay'])
        self.assertEqual(counts,{'Sol 6.2':4,'Terra 6.1':0})
        self.assertEqual(total,{'Sol 6.2':20,'Terra 6.1':9})

    def test_biography(self):
        for n,c in self.cities.items():
            prev=t.history(n)
            nxt=t.get(t.OUT/f'next/{n}.json')
            self.assertEqual(nxt['parent'],t.sha(t.prior(n)))
            self.assertEqual(nxt['day'],41679)
            self.assertEqual(nxt['price37'],prev['price37'])
            self.assertEqual(nxt['session'],t.slot(self.p,n,'R'))
            self.assertEqual(nxt['model'],t.controller(n,'R'))
            ct=prev['city']
            self.assertEqual(nxt['city']['stock'][2],ct['stock'][2]+20*(ct['capacity'][2]-ct['use'][2])-10-16)
            entry=nxt['trust38']
            self.assertEqual(set(entry),{'evidence','dispatch','notes','allocated'})
            history=Evidence.load(n,entry['evidence'])
            self.assertEqual(len(history.rows),16)
            self.assertEqual([v['after'] for v in entry['notes']],[8,16])
            for i,v in enumerate(entry['dispatch']):
                r=c['branches']['A' if i<8 else 'R']['steps'][i%8]
                self.assertEqual(r['memo'],v['memo'])
                self.assertEqual(v['met'],history.rows[i].hit(v['choice']))

    def test_offline(self):
        html=j.offline(self.data)
        self.assertEqual(html,(t.ROOT/'NOUS-38.html').read_text('utf-8'))
        self.assertNotIn('<script src=',html)
        self.assertNotIn('</script><img',j.offline({'x':'</script><img'}))
