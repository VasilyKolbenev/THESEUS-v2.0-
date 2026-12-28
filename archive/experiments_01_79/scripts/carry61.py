from nous.carry61 import submit_extra
import sys
sys.stdout.reconfigure(encoding='utf-8')
print(submit_extra(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
