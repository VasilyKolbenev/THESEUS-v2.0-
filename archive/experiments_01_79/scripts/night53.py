import sys
from nous.late53 import run
sys.stdout.reconfigure(encoding='utf-8')
print(run(sys.argv[1],' '.join(sys.argv[2:]).strip() if len(sys.argv)>2 else None))
