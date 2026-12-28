"""One read-only verification of the full corrected study."""
import sys
from contextlib import redirect_stdout
from io import StringIO
from nous import panel71 as p,view71
import delivery71,replay71,control71

def verify():
    with redirect_stdout(StringIO()):
        replay71.run()
        final=delivery71.make()
        controls=control71.compute()
    p.check(view71.offline(p.ROOT)==(p.ROOT/'NOUS-71.html').read_bytes(),'offline viewer')
    print('Experiment 71 | branches from',p.START,'to',final['last'])
    for k in p.TAGS:
        data=final['results'][k]['summary']
        surveys=final['diagnostic'][k]
        print(k,'| correctly classified',sum(r['correct'] for r in surveys),
              '| switches',data['spent'],'| delayed',data['delayed'],'| passed',data['passed'])
    print('Programmed familiar control',controls['scripts']['familiar']['summary']['passed'])
    print('Verified',p.sha(delivery71.FINAL))
if __name__=='__main__':
    if sys.argv[1:]!=['--verify']:raise SystemExit('Use --verify to replay experiment 71 without new model calls.')
    verify()
