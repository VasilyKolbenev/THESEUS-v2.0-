from nous.clause58 import submit_c
import sys
sys.stdout.reconfigure(encoding='utf-8')
print(submit_c(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
