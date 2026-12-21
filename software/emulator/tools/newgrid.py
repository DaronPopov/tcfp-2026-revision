from stimuli import *
def emit(*a): print(*(format(x if x>=0 else x%2**32,"x") for x in a),file=f)
with (w/'grid.dat').open('a') as f:
 for j in range(1560):
  cfg=[0,2,1,0,0,1,0,0,0,0,0,0,6+j%2,*[raw() for _ in range(4)],2,0]
  states=[pack(raw(),[0,1,-1,65536,-65536,raw()][(i+j)%6],raw(),raw()) for i in range(49)]
  if j<512:
   cfg[:8]=[j%256,j%8,j%3,j//8%2,j//2%4,j//5%4,j//7%4,j%2]
   cfg[12]=2+j//3%2
   if j%8==4:
    cfg[:8]=[0,4,1,1,0,1,0,0]
  if j>=1536:cfg[-1]=j-1535 if j<1556 else 1
  emit(*cfg)
  for v in states:emit(v)
