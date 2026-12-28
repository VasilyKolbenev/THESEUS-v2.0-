"""Rebuild the audit and the standalone viewer from write-once records, without inference."""
import json
import sys
from . import revise34 as ex
from . import qwen34, rotate34, letters34, monitor34, channel34, reread34, repeat34


def cases():
    cities = {}
    for n in ex.IDS:
        s = ex.history(n)
        cities[n] = dict(name=s['city']['name'], model=s['model'], project=s['will33']['allocation'],
                         aim=s['will33']['priority'], request=ex.PROJECTS[n][0],
                         menus={a:ex.investments(n,[a]).split('\n')[-1][3:] for a in ex.OPTIONS})
    return cities


def audit():
    blocks = qwen34.verify()
    rotation = rotate34.verify()
    p = ex.plan()
    raw = {}
    for n in ex.IDS:
        raw[n] = {}
        for t in ex.ALL:
            a,b = [ex.read(qwen34.path(n,t,j)) for j in (0,1)]
            if a['result']['paid'] == b['result']['paid']:
                ex.check(a['second'].split('Куда выделить')[0]==b['second'].split('Куда выделить')[0], 'Control')
            items = [a,b]
            if t in ex.MAIN:
                items.append(ex.read(repeat34.DIR/f'{n}{t}.json'))
            raw[n][t] = [dict(paid=r['result']['paid'], step=r['first'], budget=r['final'],
                              update=r['update'],initial=r['initial'],second=r['second']) for r in items]
    # For autonomous choices a changed inspection can also change the second input.
    def compare(seq):
        pairs = [(blocks[0]['rows'][n][t],blocks[1]['rows'][n][t]) for n in ex.IDS for t in seq]
        same = [(x,y) for x,y in pairs if x['paid']==y['paid']]
        return dict(total=len(pairs), sameCheck=len(same),
                    changed=sum(x['action']!=y['action'] for x,y in pairs),
                    changedSame=sum(x['action']!=y['action'] for x,y in same))
    score = dict(local=blocks, cross=compare(ex.MAIN), allCross=compare(ex.ALL),
                 baselines=ex.comparisons(), rotation=rotation, letters=letters34.verify(),
                 monitor=monitor34.verify(), channel=channel34.verify(), reread=reread34.verify(),
                 repeat=repeat34.replay())
    return dict(cities=cases(), order=p['order'], names=ex.ACTIONS, raw=raw, score=score)


def offline(data):
    def web(ext):
        return (ex.ROOT/f'web/revise34.{ext}').read_text('utf-8')
    council = ex.read(ex.ROOT/'results/council34/play.json')
    content = json.dumps(dict(data,council=council),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html = web('html').replace('<link rel="stylesheet" href="revise34.css">','<style>'+web('css')+'</style>')
    return html.replace('<script src="revise34.js"></script>',
                        '<script>window.NOUS34='+content+';</script>\n<script>'+web('js')+'</script>')


def manifest():
    # Lock source transcripts only. Both derived outputs are recomputed by verify().
    paths = [p for p in ex.OUT.rglob('*.json') if p.name not in {'files.json','scores.json','play.json'}]
    return {p.relative_to(ex.ROOT).as_posix():ex.digest(p) for p in sorted(paths)}


def verify():
    data = audit()
    ex.check(ex.read(ex.OUT/'scores.json')==data['score'],'Totals')
    ex.check(ex.read(ex.OUT/'play.json')==data,'Screens')
    ex.check(manifest()==ex.read(ex.OUT/'files.json'),'Fingerprint')
    ex.check((ex.ROOT/'NOUS-34.html').read_text('utf-8')==offline(data),'Viewer')
    return data


if __name__ == '__main__':
    if '--build' in sys.argv:
        d = audit()
        for file, value in [('scores',d['score']), ('play',d), ('files',manifest())]:
            path = ex.OUT/f'{file}.json'
            if not path.exists():
                ex.save(path,value)
            ex.check(ex.read(path)==value, 'Refuse to replace original results')
        (ex.ROOT/'NOUS-34.html').write_text(offline(d),encoding='utf-8',newline='\n')
    s = verify()['score']
    print(json.dumps(dict(local=[b['stats'] for b in s['local']],main=s['cross'],all=s['allCross'],
                          rotate=s['rotation']['stats']),indent=2))
