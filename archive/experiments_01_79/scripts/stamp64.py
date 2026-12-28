import sys
from nous.stamp64 import submit
sys.stdout.reconfigure(encoding='utf-8')
print(submit(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else None))
