import sys
from nous.repeat55 import submit
sys.stdout.reconfigure(encoding='utf-8')
print(submit(sys.argv[1],' '.join(sys.argv[2:]).strip() if len(sys.argv)>2 else None))
