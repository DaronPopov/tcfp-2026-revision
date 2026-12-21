from pathlib import Path
from random import Random
import sys
w=Path(sys.argv[1])
r=Random(303)
def num():return r.getrandbits(32)
def emit(*a):print(*(format(x,'x') for x in a),file=f)
seen=set()
with (w/'arith.in').open('w') as f:
 for i in range(100000):
  while True:
   a,b=num(),num()
   if i%2:a=(r.choice([0,2**31,65536,2**32-65536,4096])+r.randrange(-3,4))%2**32
   if (a,b) not in seen:break
  seen.add((a,b));emit(a,b)
with (w/'cores.in').open('w') as f:
 for i in range(4096):
  emit(r.getrandbits(128),i%256,i//256%8,[0,1,2,3][i%4] if i%257 else 255,i//2048,i%4,i//4%4,i//16%4,i%2,num(),r.randrange(256),num(),r.choice([0,1,2**31,2**31-1,num()]))
