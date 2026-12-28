import argparse
from nous import life65
if __name__=='__main__':
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group()
    for flag in ('prepare','run','voice','verify'):mode.add_argument('--'+flag,action='store_true')
    mode.add_argument('--continue-life',type=int)
    args=p.parse_args()
    if args.prepare:life65.prepare()
    elif args.run:print(life65.run(True)[1]['scores']['tests'])
    elif args.voice:print(life65.llm(True)['qwen'])
    elif args.continue_life is not None:life65.resume(args.continue_life)
    else:
        r=life65.llm()
        print('OK',r['scores']['tests'],r['qwen'])
