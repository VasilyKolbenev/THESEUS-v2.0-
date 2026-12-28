import sys
from nous.station47 import terminal
sys.stdout.reconfigure(encoding='utf-8')
print(terminal(sys.argv[1],' '.join(sys.argv[2:]) if len(sys.argv)>2 else None))
