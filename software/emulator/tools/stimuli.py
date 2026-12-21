from random import Random
from pathlib import Path
import sys
w=Path(sys.argv[1]);w.mkdir(parents=True)
rng=Random(303)
def emit(*a): print(*(format(x if x>=0 else x%2**32,'x') for x in a),file=f)
def raw():return rng.getrandbits(32)
def pack(*a):return sum((x%2**32)<<(32*i) for i,x in enumerate(a))
with (w/'grid.dat').open('w') as f:
 for j in range(544):
  a=[raw() for _ in range(4)]
  cfg=[j%256,j%8,j%3,j//8%2,j//2%4,j//5%4,j//7%4,j%2,raw(),j%256,raw(),0,j//3%2,*a,2,0]
  states=[rng.getrandbits(128) for _ in range(49)]
  if j%8==4:
   cfg=[0,4,1,1,2,1,0,0,0,0,0,0,0,0,0,0,0,3,0]
   states=[pack(raw(),0 if i%2 else 65536,raw(),0) for i in range(49)]
  if j>=512:cfg=[0,3,1,1,0,1,0,0,0,0,0,1 if j>=536 else 0,0,0,0,0,0,65535,j-511 if j<536 else 0]
  emit(*cfg)
  for v in states:emit(v)
