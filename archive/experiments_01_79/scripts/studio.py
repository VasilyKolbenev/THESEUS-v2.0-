import sys
from nous.studio42 import submit
sys.stdout.reconfigure(encoding='utf-8')
print(submit(sys.argv[1], ' '.join(sys.argv[2:]) if len(sys.argv)>2 else None))
