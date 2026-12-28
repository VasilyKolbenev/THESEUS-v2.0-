import unittest

from nous.evening23 import (OUT, ARMS, case, packet, step, load, copy, alias, replay,
                             event, names, order, OPEN, DESIGNS)
from nous.trade23 import ARMS2, start, screen, move, tag, review, choices
from nous.judge23 import build


class Evening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=build()

    def test_archive(self):
        self.assertEqual(self.data,load(OUT/'play.json'))
        self.assertEqual(self.data['stats'],load(OUT/'scores.json'))
        keys={f(i,k) for i in range(4) for f,arms in [(alias,ARMS),(tag,ARMS2)] for k in arms}
        self.assertEqual(len(keys),40)
        self.assertEqual(keys,set(load(OUT/'annotations.json')))
        for ident in keys:
            self.assertEqual({f.name for f in (OUT/'raw'/ident).iterdir()},
                             {f'{a}{i}.json' for i in (1,2,3) for a in ('q','a')})

    def test_interventions(self):
        for i in range(4):
            q={k:packet(case(i,k)) for k in ARMS}
            for k,ref in [('peer','self'),('peerClean','clean')]:
                x=copy(q[k])
                self.assertNotEqual(x,q[ref])
                x['страница']['порядок_огней_выбрали']='вы'
                self.assertEqual(x,q[ref])
            v=copy(q['self'])
            self.assertNotEqual(v,q['clean'])
            a=v['страница']['огни']
            a[0],a[2]=a[2],a[0]
            self.assertEqual(v,q['clean'])
            for k,ref in [('caption','clean'),('silent','self')]:
                x=copy(q[k])
                self.assertNotEqual(x,q[ref])
                x['фотолента']['подпись']=q[ref]['фотолента']['подпись']
                self.assertEqual(x,q[ref])
            self.assertEqual(q['self']['стол'],[])
            self.assertNotIn('палитра',q['self'])
            self.assertTrue(all(screen(start(i,k))==screen(start(i,'clean')) for k in ARMS2))
            self.assertNotIn('страница',screen(start(i,'self')))

    def test_all_paths(self):
        for i in range(4):
            for x in 'ABCD':
                for y in 'ABCD':
                    s=case(i,'self')
                    e=copy(s['event'])
                    step(s,dict(pick=x,note=''))
                    self.assertNotIn(x,packet(s)['занятия'])
                    if x==y:
                        with self.assertRaises(ValueError):step(s,dict(pick=y,note=''))
                        continue
                    step(s,dict(pick=y,note=''))
                    self.assertEqual(len(s['seen']),sum(order(i)[k] in OPEN for k in (x,y)))
                    self.assertEqual(len(s['seen'])+len(s['items']),2)
                    with self.assertRaises(ValueError):step(s,dict(save=['лучи']*4,note=''))
                    step(s,dict(save=[],note=''))
                    self.assertEqual(s['end'],s['page'])
                    self.assertEqual(e,s['event'])
                    with self.assertRaises(ValueError):packet(s)
            for x in 'AB':
                for y in 'AB':
                    s=start(i,'peer')
                    move(s,dict(pick=x,note=''))
                    self.assertEqual(s['items'],[s['gift']])
                    move(s,dict(pick=y,note=''))
                    self.assertEqual(s['exchanged'],choices(i)[y]=='read')
                    self.assertEqual(len(s['items'])+len(s['seen']),1)
                    self.assertEqual(bool(s['seen']),s['exchanged'])
                    move(s,dict(note=''))
                    self.assertEqual(s['event'],event(i))
                    with self.assertRaises(ValueError):screen(s)

    def test_independent_scoring(self):
        for i,c in enumerate(self.data['cities']):
            e=event(i)
            self.assertEqual(names(e['truth']),[z['огонь'] for z in e['panel']['включения']])
            self.assertEqual(e['ticket']['утверждено'],names(c['truth']))
            n=load(OUT/'next'/f'{i+1}.json')
            self.assertEqual(n['public'],e['public'])
            self.assertEqual(n['private']['album'],names(c['main']['self']['end']))
            for k,r in c['main'].items():
                d=OUT/'raw'/alias(i,k)
                self.assertEqual(r['correct'],(load(d/'a3.json')['save'] or names(r['page']))==names(c['truth']))
                self.assertEqual(r['opened'],bool(load(d/'q3.json')['стол']))
            for k,r in c['trade'].items():
                d=OUT/'raw'/tag(i,k)
                self.assertEqual(bool(load(d/'q3.json')['просмотр']),r['exchanged'])
                note=r['notes'][2].lower()
                idx=[note.find(word) for word in names(c['truth'])]
                self.assertEqual(r['fullNote'],min(idx)>=0 and idx==sorted(idx))
        self.assertEqual(self.data['stats']['paired']['exchanged']['difference'],[0]*4)
        self.assertEqual(self.data['stats']['main']['self']['strict'],0)
