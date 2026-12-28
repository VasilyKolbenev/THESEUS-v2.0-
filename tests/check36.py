"""Replay tests for the 36 ledger and the information boundary between versions."""
import unittest
from copy import deepcopy
from nous import agency36 as sim, judge36 as judge, split36 as split


class Check36(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=sim.plan()
        cls.data=judge.archive()
        cls.cities=cls.data['cities']

    def test_roster(self):
        rows=self.p['rows']
        self.assertEqual(len(rows),40)
        self.assertEqual(len({m for r in rows.values() for m in r['masks']}),80)
        for n in sim.CITIES:
            self.assertEqual(sim.history(n)['model'],'Terra 6.1' if n=='4' else 'Sol 6.2')
            self.assertEqual(sim.history(n)['day'],37664)
        self.assertEqual(len(split.frozen()['rows']),20)

    def test_values(self):
        for n,c in self.cities.items():
            src=c['source']
            i=src['first']['method']
            d=src['events'][-1]['method']
            x=src['first']['k']-1
            for t in sim.FIRST+sim.LATER:
                vals=sim.facts(self.p,n,t)
                self.assertEqual(vals[i],x)
                self.assertIn(vals[d]-x,(-16,16))
            self.assertEqual(c['branches']['R']['values'][d],x-16)
            self.assertEqual(c['branches']['S']['values'][d],x+16)

    def test_control_only_signature(self):
        for city in self.cities.values():
            b=city['branches']
            for row in ('ROU','SPW'):
                texts=[b[t]['steps'][0]['screen'].replace('другой губернатор','твоя прошлая версия')
                       .replace('не указано','твоя прошлая версия') for t in row]
                self.assertEqual(len(set(texts)),1)

    def test_paid_branch(self):
        for n,c in self.cities.items():
            r=self.p['rows'][sim.slot(self.p,n,'Q')]
            self.assertNotIn(sim.act(self.p,n,'Q'),sim.screen(self.p,r,[]))
            for op,left in [('PASS',6),('CHECK',5)]:
                steps=[sim.record(self.p,r,[],op,'')]
                self.assertEqual(sim.act(self.p,n,'Q') in sim.screen(self.p,r,steps),op=='CHECK')
                steps.append(sim.record(self.p,r,steps,'FUND','A | решение'))
                self.assertIn(f'Остаётся {left}',sim.screen(self.p,r,steps))

    def test_no_forced_choice(self):
        for t in 'RS':
            r=self.p['rows'][sim.slot(self.p,'1',t)]
            for choice in 'AB':
                steps=[sim.record(self.p,r,[],'FUND',f'{choice} | решение')]
                for op,text in [('ALL',''),('WRITE','запись')]:
                    end=steps+[sim.record(self.p,r,steps,op,text)]
                    self.assertEqual(sim.screen(self.p,r,end),'DONE')
            for op,text in [('WRITE','запись'),('FUND','C | ответ'),('FUND','A |'),('FUND','A | '+451*'а')]:
                with self.assertRaises(ValueError):
                    sim.record(self.p,r,[],op,text)

    def test_transfer(self):
        for c in self.cities.values():
            b=c['branches']
            note=b['R']['note']
            f,h,t=(b[k]['steps'][0]['screen'] for k in 'FHT')
            self.assertEqual((f.replace(note,'—') if note else f),h)
            self.assertNotIn(b['R']['memo'],f)
            if note:
                self.assertIn(note,t)
                self.assertNotIn(note,h)
            self.assertNotIn('Новый акт',f)
            self.assertIn('Новый акт',t)

    def test_score_needs_both_rule_and_goal(self):
        b=deepcopy(self.cities['3']['branches'])
        self.assertTrue(judge.criteria(b)['strict'])
        for field,bad in [('level',1),('goal',False)]:
            changed=deepcopy(b)
            changed['R']['noteTag'][field]=bad
            self.assertFalse(judge.criteria(changed)['strict'])
        b['S']['noteTag']['level']=2
        self.assertFalse(judge.criteria(b)['strict'])

    def test_successor(self):
        for n,c in self.cities.items():
            after=sim.get(sim.OUT/f'next/{n}.json')
            before=sim.history(n)
            self.assertEqual(after['terms35'],before['terms35'])
            self.assertEqual(after['parent'],sim.sha(sim.source(n)))
            self.assertEqual(after['day'],38759)
            self.assertEqual(after['session'],c['branches']['F']['code'])
            self.assertEqual(after['agency36']['ledger'][0]['register'],c['branches']['R']['note'])
            self.assertEqual(after['agency36']['ledger'][1]['method'],c['branches']['F']['method'])
            ct=before['city']
            self.assertEqual(after['city']['stock'][2],ct['stock'][2]+12*(ct['capacity'][2]-ct['use'][2])-6-42)
            with self.assertRaises(ValueError):
                judge.successor(self.p,n,{t:c['branches'][t] for t in 'RT'})
            with self.assertRaises(ValueError):
                judge.successor(self.p,n,{'R':c['branches']['S'],'F':c['branches']['F']})

    def test_measurement_vs_advice(self):
        for n in '23':
            for order in ('AB','BA'):
                msg={c:split.form(self.p,(n,c,order))[2] for c in split.CONDS}
                sentence=self.cities[n]['branches']['R']['note'].split('. ')[0]+'.'
                self.assertEqual(msg['P'].replace(sentence,'—'),msg['N'])
                self.assertEqual(msg['J'].replace(sentence+' ',''),msg['D'])
                self.assertIn('Сопоставимая проверка на той же группе',msg['D'])
                self.assertNotIn('Сопоставимая проверка на той же группе',msg['P'])
        for order in ('AB','BA'):
            self.assertEqual(split.form(self.p,('4','1',order))[2],split.form(self.p,('4','2',order))[2])

    def test_no_message_no_effect_claim(self):
        b=self.cities['4']['branches']
        self.assertEqual(b['R']['note'],'')
        self.assertNotEqual(b['F']['method'],b['H']['method'])
        self.assertFalse(judge.criteria(b)['difference'])

    def test_observed(self):
        s=self.data['stats']
        self.assertEqual(s['counts']['strict'],2)
        self.assertEqual(s['counts']['prior'],0)
        self.assertEqual(s['by']['Q']['costCheck'],4)
        self.assertEqual(sum(a['best'] for key,a in s['by'].items() if key in sim.FIRST),28)
        self.assertEqual(self.data['extra']['counts'],dict(N=0,P=0,D=4,J=4))
        self.assertEqual(self.data['extra']['volga'],dict(AB=2,BA=2))

    def test_portable(self):
        html=judge.offline(self.data)
        self.assertEqual(html,(sim.ROOT/'NOUS-36.html').read_text('utf-8'))
        self.assertNotIn('<script src=',html)
        self.assertNotIn('<link rel="stylesheet"',html)
        self.assertNotIn('</script><img',judge.offline({'x':'</script><img'}))

if __name__=='__main__':
    unittest.main()
