import sys
from nous.tower53 import run_panel
sys.stdout.reconfigure(encoding='utf-8')
print(run_panel(sys.argv[1],' '.join(sys.argv[2:]).strip() if len(sys.argv)>2 else None))
