from nous.open58 import engine
import sys
sys.stdout.reconfigure(encoding='utf-8')
print(engine.submit(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
