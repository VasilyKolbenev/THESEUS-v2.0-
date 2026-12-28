from nous.replay57 import submit_b
import sys
sys.stdout.reconfigure(encoding='utf-8')
print(submit_b(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
