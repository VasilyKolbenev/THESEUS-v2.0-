import sys
from nous.checkpoint43 import console
sys.stdout.reconfigure(encoding='utf-8')
print(console(sys.argv[1],' '.join(sys.argv[2:]) if len(sys.argv)>2 else None))
