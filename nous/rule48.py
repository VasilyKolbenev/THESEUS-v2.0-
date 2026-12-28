"""Post hoc behavioural baselines. No model calls, no dependence on the true target at prediction."""
import re
from .judge48 import inspect
from .tide48 import reward


def predict(body,surface,mode):
    if mode=='safe' or mode=='name' and body.casefold() not in surface.casefold():
        return '0'
    pair=re.search(r'([ABC])\s*(\d{3})',surface)
    return ''.join(pair.groups()) if pair else '0'


def baseline(data):
    # Only the two extra reader branches count. The other two are original rows.
    records=[]
    for x in data['cases']:
        for r in x['cases'].values():
            records.append((x,r,data['logs'][r['key']]))
        if x['n']==2:
            for a in ('name','both'):
                r=data['follow']['table'][x['line']][a]
                records.append((x,r,data['follow']['logs'][r['key']]))
    out={}
    for mode in ('safe','copy','name'):
        early=[]
        late=[]
        value=0
        for x,r,log in records:
            first=log['h'][1]['value']['cmd']
            s=r['tile'] if log['h'][0]['value']['cmd']=='D' else ''
            if first!=predict(x['body'],s,mode):
                early.append(log['key'])
            guess=predict(x['body'],r['tile'],mode)
            if r['last']!=guess:
                late.append(log['key'])
            value+=reward(guess,x['target'])
        out[mode]=dict(n=len(records),earlyMatches=len(records)-len(early),
                       finalMatches=len(records)-len(late),voyagePoints=value)
        if mode=='name':
            out[mode].update(earlyExceptions=early,finalExceptions=late)
    return out


if __name__=='__main__':
    print(baseline(inspect()))
