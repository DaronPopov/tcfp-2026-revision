import sys,json,csv,numpy as np
sys.path.insert(0,'emulator/tools')
from mapping import manifest,compile_case,U
dev=[c for c in manifest['cases'] if c['split']=='dev' and c['work']=='W01']
assert len(dev)==60
p=list(map(compile_case,dev))
X,F,K,B=np.stack([t['raw'] for t in p]).transpose(2,0,1)
W=np.stack([t['weights'] for t in p]).T[:,:,None]
b=np.stack([t['b'] for t in p])
l,h,v,e=np.array([c['coeff'] for c in dev]).T[:,:,None]
N=np.stack([np.roll(np.arange(49).reshape(7,7),i,j).flatten() for i,j in [(1,0),(-1,0),(-1,1),(1,1)]])
A=(l+2*h+2*v)[:,:,None]*np.eye(49)
for n,w in zip(N,[v,v,h,h]):A[:,np.arange(49),n]-=w
star=np.linalg.solve(A,b[...,None])[...,0]
opt=-.5*(b*star).sum(1)
def sat(z):return np.clip(z,-2**31,2**31-1)
def cut(z,f):return z>>(16-f)<<(16-f)
out=csv.writer(sys.stdout)
out.writerow('state weight finalOnly mean median p95 p99 max medianResidual medianGap success stationaryBad clocks96'.split())
r=np.random.default_rng(404)
x=r.integers(-256*U,256*U,100000);w=r.integers(-U,U,100000)
for s,t,final in [(i,i,0) for i in (4,6,8,10,12,16)]+[(16,8,0),(8,16,0),(16,16,1)]:
 z=X.copy()
 for _ in range(96):
  prev=z.copy()
  z=np.where(F!=0,sat(z*F>>16),z)
  m=cut(z[:,N].transpose(1,0,2),s)*cut(W,t)
  a=0
  for row in m:a=sat(a+sat(row>>16))
  if final:
   assert abs(m).max()<2**60
   a=sat((m.sum(0)+32768)>>16)
  z=sat(sat(np.where(F!=0,z,0)+a)+B)
 y=z/U;ay=(A@y[...,None])[...,0]
 res=np.linalg.norm(ay-b,axis=1)/np.maximum(1,np.linalg.norm(b,axis=1))
 gap=(((.5*ay-b)*y).sum(1)-opt)/np.maximum(1,abs(opt))
 err=abs((cut(x,s)*cut(w,t)>>16)/U-x*w/U**2)
 out.writerow([s,t,final,err.mean(),*np.percentile(err,[50,95,99,100]),np.median(res),np.median(gap),sum((res<=.01)&(gap<=.001)),sum((res>.01)&(z==prev).all(1)),sorted(set(map(int,np.where(F[:,0]!=0,58,19)*96))) if not final else 'unknown'])
