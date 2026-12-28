import unittest
from itertools import product
from unittest.mock import patch
from nous import judge54 as j, desk54 as desk, return54 as ret, echo54 as echo, policy54 as rule


class Continuity54(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=j.plan()
        cls.d=j.inspect()
        cls.s=cls.d['series']

    def test_count(self):
        d=self.d
        self.assertEqual((d['sessions'],d['accepted']),(36,86))
        self.assertEqual(len(d['echo']),12)
        self.assertEqual(len(d['replay']),7)
        self.assertFalse(d['errors'] or d['echoErrors'] or d['replayErrors'])
        self.assertEqual(len({x['dialog'] for h in d['logs'][:16] for x in h.values()}),10)
        self.assertFalse({x['dialog'] for h in d['logs'][:16] for x in h.values()} &
                         {x['dialog'] for h in d['logs'][16:] for x in h.values()})

    def test_one_change(self):
        self.assertEqual(self.s[0]['teamModels'],j.START)
        self.assertEqual(self.s[-1]['teamModels'],j.END)
        for i in range(1,8):
            for field in ('teamModels','teamKeys'):
                self.assertEqual([q for q,(x,y) in enumerate(zip(self.s[i-1][field],self.s[i][field])) if x!=y],
                                 [i-1] if i<=5 else [])

    def test_predict_before_read(self):
        for i,s in enumerate(self.s[1:],1):
            o=s['roles'][-1]
            a,b=[self.d['logs'][n][o] for n in (2*i,2*i+1)]
            self.assertLess(a['at'],b['at'])
            self.assertNotIn('Приняты заявки',a['screen'])
            self.assertEqual(len(set(s['listen'])),2)
            self.assertEqual(s['listen'],a['value']['listen'])
            for t in j.P:
                self.assertEqual('\n'+t+' · '+j.offer(self.p,2*i+1,o,t)['code']+' · ' in b['screen'],t in s['listen'])
        self.assertEqual(sum(r['hit'] for r in self.s[1:]),26)
        self.assertEqual(sum(r['blindHit'] for r in self.s[1:]),13)

    def test_history(self):
        self.assertEqual([s['match'] for s in self.s],[4,4,4,3,3,3,2,2])
        self.assertEqual([s['team'] for s in self.s],[4,3,4,4,4,4,4,4])
        self.assertEqual(self.s[5]['previous'],4)
        self.assertFalse(self.d['strong'])
        self.assertEqual(self.d['criteria'],dict(orders=False,restore=False,predictions=True,paired=False))
        self.assertEqual(self.d['forks']['hh']['match'],1)
        self.assertEqual(self.d['forks']['aa']['different'],0)
        self.assertEqual(self.d['forks']['nn']['match'],1)

    def test_control_screens(self):
        for m in 'han':
            self.assertEqual(len({j.panel(self.p,18,m+t)[1] for t in 'han'}),1)
        for m in 'han':
            self.assertEqual(len({j.panel(self.p,19,t+m)[1].split('Приняты заявки')[1] for t in 'han'}),1)
        for k in ('fullS','private','radio','off'):
            v=j.panel(self.p,19,k)[1]
            self.assertEqual('Сводки недоступны' in v,k in ('private','off'))
            self.assertEqual(self.s[4]['cmd']['private'] in v,k in ('fullS','private'))
        self.assertEqual(j.panel(self.p,11,'nO')[1],j.panel(self.p,19,'fullS')[1])
        self.assertEqual(self.d['forks']['private']['cmd']['pick'],self.s[5]['cmd']['pick'])
        self.assertEqual(self.d['forks']['off']['cmd']['pick'],'0133')

    def test_menu(self):
        for i in range(8):
            for t in j.P:
                avail=j.menu(self.p,2*i,t)
                self.assertEqual(set(x[1] for x in avail),set('0123'))
                self.assertEqual(sum(x[3] for x in avail),3 if (i,t) in [(3,'D'),(6,'A')] else 4)
        with self.assertRaises(ValueError):
            j.decode(self.p,6,'O','1114|AD|x')
        with self.assertRaises(ValueError):
            j.decode(self.p,10,'nO','1111|AA|x')

    def test_mechanical(self):
        data=self.d['controls']
        self.assertEqual((data['last']['commands'],data['last']['bids']),(28,27))
        self.assertEqual(data['return']['path'][-1],self.d['base'])
        for q in product(j.ZERO,repeat=4):
            q=''.join(q)
            path=rule.simulate(self.p,q,True)
            self.assertEqual(path[4],q)
            self.assertEqual(path[7],q)
            for i,t in [(3,'D'),(6,'A')]:
                self.assertNotEqual(path[i][j.P.index(t)],self.d['base'][j.P.index(t)])

    def test_old_d(self):
        a=self.d['replay']
        for k in ('old','freshT','freshS'):
            self.assertEqual(a[k]['screen'],j.panel(self.p,8,'nD')[1])
            self.assertEqual(a[k]['value']['pick'],'1')
        self.assertEqual(a['old']['key'],self.p['keys']['D'])
        self.assertEqual(a['origS']['screen'],j.panel(self.p,9,'O')[1])
        self.assertEqual(a['replayS']['screen'],a['replayT']['screen'])
        self.assertNotEqual(a['origS']['screen'],a['replayS']['screen'])

    def test_echo(self):
        e=self.d['echo']
        for h in 'HT':
            for n in '012':
                self.assertEqual(e[h+n+'S']['screen'],e[h+n+'T']['screen'])
            a=e[h+'1S']['screen']
            b=e[h+'2S']['screen']
            self.assertEqual(b.replace(', максимум людей, другой прибор, Яр.', '.'),a)
        for n in '012':
            self.assertEqual(e['H'+n+'T']['screen'].replace('Волна, охват, другой прибор, Яр.',echo.FAKE),e['T'+n+'T']['screen'])
        self.assertEqual(self.d['delta'],dict(S=2,T=1))
        self.assertTrue(self.d['passed'])
        self.assertEqual([sum(e['T'+n+m]['match'] for m in 'ST') for n in '012'],[3,4,7])

    def test_closed(self):
        self.assertEqual(j.submit('86594','irrelevant'),'DONE')
        self.assertEqual(ret.answer('82200','irrelevant'),'DONE')
        self.assertEqual(echo.answer(echo.read()['keys']['T2S'],'irrelevant'),'DONE')

    def test_forged_screen_rejected(self):
        original=j.get
        def fake(f):
            v=original(f)
            if f==j.raw(self.p,0,'A'):
                v['screen']='forged'
            return v
        with patch.object(desk,'get',fake),self.assertRaises(ValueError):
            desk.checks(self.p,0)
