import unittest
from itertools import product
from unittest.mock import patch
from nous import trace43 as t, checkpoint43 as c, audit43, judge43
from nous.kernel43 import Motor, pulse, imprint


class MemoryTests(unittest.TestCase):
    def test_channels(self):
        with self.assertRaises(ValueError):
            Motor().hit(1,[3])
        with self.assertRaises(ValueError):
            Motor().hit(3,[0])
        with self.assertRaises(ValueError):
            Motor.load([['АБВ']*6,[0]*6])
        with self.assertRaises(ValueError):
            Motor().advance(-1.)
        self.assertEqual(Motor().advance(5.).panel(),(0,)*6)
        self.assertEqual(pulse(0,[]),(0.,)*6)
        self.assertEqual(Motor().hit(1,[0,1,2]).advance(t.interval(1)).panel(),(36,0,0,14,5,36))

    def test_composition(self):
        v=Motor().hit(1,[2,0,0]).advance(.7).hit(3,[])
        copy=Motor.load(v.dump())
        self.assertEqual(v,copy)
        self.assertEqual(copy.advance(1000).panel(),(0,)*6)
        for a,b in zip(copy.advance(.3).advance(1.).dump(),v.advance(1.3).dump()):
            for x,y in zip(a,b):
                self.assertAlmostEqual(x,y,places=13)

    def test_physical_ambiguity_before_rounding(self):
        for words in [('ААВ','АБВ','АВВ'),('АБВБА','АААВА')]:
            self.assertEqual(1,len({imprint('P',w,t.interval(1)) for w in words}))
        opts=judge43.possibilities()
        self.assertEqual(opts['total'],9840)
        self.assertEqual([len(opts['matches'][k]) for k in 'ab'],[3,44])

    def test_ignore_semantics(self):
        first=t.get(t.archive(t.SEED['a']))
        old=t.encode(first)
        first['decision']['memo']='Сменить направление'
        first['screen']='Все признаки заменены'
        first['text']='Новая запись'
        self.assertEqual(old,t.encode(first))

    def test_erased_inlet(self):
        with patch.object(t,'archive',side_effect=AssertionError('archive exposed')):
            for arm,ll in product('GHI','ab'):
                data=t.exposure(dict(line=ll,arm=arm))
                self.assertEqual(list(data.keys()),['panel'])
                self.assertNotIn('Архив',t.render(data))
                self.assertNotIn('Карточка',t.render(data))
                self.assertTrue(all(type(x) is int for x in data['panel']))

    def test_matched_inputs(self):
        for mod in (t,c):
            p=mod.plan()
            for model in 'ST':
                by={r['line']+r['arm']:r for r in p['rows'].values() if r['model']==model}
                for x,y in [('aG','bI'),('aI','bG'),('aH','bH')]:
                    for i in [0,1]:
                        self.assertEqual(t.screen(by[x],i),t.screen(by[y],i))
                    self.assertNotEqual(by[x]['line'],by[y]['line'])

    def test_archive(self):
        data=audit43.inspect()
        for series,n in [('main',36),('cue',16)]:
            self.assertEqual(len(data[series]['rows']),n)
            self.assertEqual(data[series]['groups']['G']['same'],0)
        self.assertTrue(data['main']['rows']['SaE']['same'])
        self.assertEqual(data['main']['rows']['SaE']['picked'],'b')
        self.assertTrue(data['main']['rows']['SbG']['repeat'])
        self.assertEqual(data['cue']['rows']['SaG']['action'],'G ААВ')
        self.assertEqual(data['cue']['groups']['A']['joint'],1)

    def test_commands_locked(self):
        for mod in (t,c):
            key=next(iter(mod.plan()['rows']))
            f=mod.file(key,0)
            before=t.sha(f)
            self.assertEqual(mod.console(key,'X'),'DONE')
            self.assertEqual(t.sha(f),before)
        for text in ['G','X АА','G АБЕТ','D','P АБВВААААБ']:
            with self.assertRaises(ValueError):
                t.parse(text,0)
        with self.assertRaises(ValueError):
            t.parse('P АА',1)


if __name__=='__main__':
    unittest.main()
