from nous.swap59 import submit_alt
import sys
sys.stdout.reconfigure(encoding='utf-8')
print(submit_alt(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
