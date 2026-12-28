from nous.trace56 import submit
import sys
print(submit(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None))
