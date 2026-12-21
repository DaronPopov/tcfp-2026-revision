from bench import *
from random import Random
rng=Random(4044)
def sat(x):return max(-2**31,min(2**31-1,x))
def mul(x,y):return sat(x*y>>16)
def raw():return rng.randrange(-2**31,2**31)
def states(x):
 for t in x:print(''.join('%08x'%(v%2**32) for v in reversed(t)),file=f)
for n in [1,2,3,7]:
 w=Path(sys.argv[1]+str(n)).resolve()
 prep(w)
 with (w/'matrix.in').open('w') as f:
  for i in range(68):
   weights=[raw() if i>30 else rng.randrange(-65536,65536) for _ in range(4)]
   print(*('%08x'%(v%2**32) for v in weights),file=f)
   x=[(raw(),[0,1,-1,32768,-65536,raw()][i%6],raw(),raw()) for j in range(n*n)]
   states(x)
   for step in range(3):
    y=[]
    for j,(p,a,k,b) in enumerate(x):
     r,c=divmod(j,n)
     k=0
     for (u,v),wgt in zip([(r-1,c),(r+1,c),(r,c+1),(r,c-1)],weights):
      k=sat(k+mul(x[u%n*n+v%n][0],wgt))
     y.append((sat(sat(mul(p,a)+k)+b),a,k,b))
    x=y;states(x)
 log=bench(w,'self','self',n)
 assert log.count('clocks')==68
 print(n,68*3*n*n,'matched')
