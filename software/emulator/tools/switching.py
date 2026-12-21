from random import Random
from pathlib import Path
import subprocess,sys,math
r=Random(4042)
def sat(x):return min(2**31-1,max(-2**31,x))
def h(x):
 if x==0:return 0
 k=abs(x)//4096
 return (-1 if x<0 else 1)*(65536 if k>=64 else round(math.tanh((k+.5)/16)*65536))
w=Path(sys.argv[1]);w.mkdir()
expected=[]
with (w/'switch.in').open('w') as f:
 for j in range(4096):
  mode=j%4
  a=[r.randrange(-2**31,2**31) if j%8<4 else r.randrange(-320000,320000) for _ in range(8)]
  print(mode,*(format(x%2**32,'x') for x in a),file=f)
  y=0
  for x,b in zip(a,a[4:]):
   if mode&1:x=h(x)
   if not mode:x=x//4096*4096;b=b//4096*4096
   y=sat(y+sat(x*b//65536))
  expected.append(y%2**32)
subprocess.run([sys.executable,'tools/sim.py',w,'switching'],check=True)
assert [int(x,16) for x in (w/'switching.out').read_text().splitlines() if '$finish' not in x]==expected
print('4096 changing transactions matched')
