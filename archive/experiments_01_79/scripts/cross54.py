import sys
from nous.echo54 import answer
sys.stdout.reconfigure(encoding='utf-8')
print(answer(sys.argv[1],' '.join(sys.argv[2:]).strip() if len(sys.argv)>2 else None))
