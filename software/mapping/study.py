"""Evaluate the frozen manifest. The host never uses a gradient or solver feedback."""
from mapping import R,manifest,export,quant,U
from pathlib import Path
import sys,json,csv,hashlib,gzip,subprocess as sp,math
import numpy as np
from numpy.linalg import norm
exe=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
cap=manifest['cap']
sites=np.arange(49).reshape(7,7)
neighbors=np.stack([np.roll(sites,k,axis).flatten() for axis,k in [(0,1),(0,-1),(1,-1),(1,1)]])
def dump(name,rows):
 with (out/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def decode(words):
 values=np.frombuffer(bytes.fromhex(''.join(words)),dtype='>i4')
 return values.reshape(49,4)[:,::-1].astype('i8')
def emulated(c,p,path):
 text=sp.check_output([exe,'program',path],text=True,timeout=15)
 steps=[];replies=[]
 for line in text.splitlines():
  key,*v=line.split()
  if key=='reply':replies.append(bytes.fromhex(v[0]))
  else:steps.append((int(v[0]),decode(v[1:])))
 assert len(steps)==cap*len(p['ops']) and replies[:3]==[bytes([6])]*3 and replies[3]==bytes.fromhex('00010004')
 assert replies[4]==bytes([6])+steps[-1][1].astype('>i4').tobytes()
 return steps,sum(map(len,replies))+sum(map(len,p['packets']))
def finite(p,x,full,nonlinear):
 # Per-instruction evaluation for a second check and clip counting.
 clips=0
 def sat(v):
  nonlocal clips
  clips+=int(((v>2147483647)|(v< -2147483648)).sum())
  return np.clip(v,-2147483648,2147483647)
 for op in p['ops']:
  taps=x[neighbors,0]
  if nonlinear:
   # Values reconstructed from 64 midpoint samples, checked separately on every phase.
   idx=np.abs(taps)//4096
   taps=np.sign(taps)*np.where(idx>=64,U,np.rint(U*np.tanh((idx+.5)/16))).astype('i8')
  w=p['weights'][:,None]
  prod=(taps*w)>>16 if full or nonlinear else ((taps>>0)*(w>>0))*256
  v=np.zeros(49,dtype='i8')
  for row in sat(prod):v=sat(v+row)
  if op in (0x401,0x442) or w.any():x[:,2]=v
  if op==0x401:x[:,1]=x[:,0];x[:,0]=sat(v+x[:,3])
  elif op==0x442:x[:,0]=sat(sat(sat((x[:,0]*x[:,1])>>16)+v)+x[:,3])
  elif op==0x42b:x[:,0]=x[:,2]
  elif op==0x44a:x[:,0]=sat((x[:,0]*x[:,1])>>16)
  else:x[:,0]=sat(x[:,0]+x[:,2 if op==0x488 else 3])
 return clips
def study(c,p,path):
 name=c['id'];g=c['group'];work=c['work']
 lam,h,v,eta=c['coeff'];b=p['b'];x=p['x'].copy()
 nonlinear=work=='W04';singular=lam==0 and work=='W02'
 A=(lam+2*(h+v))*np.eye(49)
 for row,k in zip(neighbors,[v,v,h,h]):A[np.arange(49),row]-=k
 eig=np.linalg.eigvalsh(A)
 vals=np.array([lam+2*h*(1-math.cos(2*math.pi*i/7))+2*v*(1-math.cos(2*math.pi*j/7)) for i in range(7) for j in range(7)])
 assert max(abs(np.sort(vals)-eig))<1e-11
 objective=work in ['W01','W02','W06']
 minimum=objective and lam>=0
 def gauge(y):return y-y.mean() if singular else y
 def energy(y):return float(.5*y@(A@y)-y@b)
 def residual(y):return norm(A@y-b)/max(1,norm(b))
 def update(y):
  if nonlinear:return eta*np.tanh(y[neighbors]).sum(0)
  return y-eta*(A@y-b)
 if minimum:
  optimum=np.linalg.solve(A+(np.ones((49,49))/49 if singular else 0),b)
  optimum=gauge(optimum)
  assert residual(optimum)<1e-9
  optimum_energy=energy(optimum)
 def gap(y):return (energy(y)-optimum_energy)/max(1,abs(optimum_energy))
 def error(y):return norm(gauge(y)-optimum)/max(1,norm(optimum))
 steps,traffic=emulated(c,p,path)
 cost=len(p['ops']);raw=p['raw'].copy();wide=raw.copy()
 start=raw[:,0].sum()/U
 first_repeat=period=clips=up=stalls=false=0;seen={};peak=drift=0.;lowest=math.inf
 previous=None;first_hit=-1
 for t in range(cap+1):
  count=0
  if t:
   previous=y
   x=update(x)
   count=finite(p,raw,True,nonlinear);clips+=count
   finite(p,wide,True,nonlinear)
   assert np.array_equal(raw,steps[t*cost-1][1]),(name,t)
  y=raw[:,0]/U;z=wide[:,0]/U
  delta=float(np.max(abs(y-previous))) if t else None
  key=raw[:,0].tobytes()
  if key in seen and not period:period=t-seen[key];first_repeat=t
  seen[key]=t
  if t and objective and energy(y)>energy(previous)+1e-10:up+=1
  if t and delta==0:stalls+=1
  if t and delta==0 and minimum and residual(y)>.01:false+=1
  success=minimum and residual(y)<=.01 and gap(y)<=.001
  if success and first_hit<0:first_hit=t
  peak=max(peak,max(abs(y)));drift=max(drift,abs(y.sum()-start));lowest=min(lowest,min(y))
  clocks=steps[t*cost-1][0] if t else 0
  pathdata.append(dict(id=name,t=t,cycles=clocks,E=energy(y) if objective else None,Eideal=energy(x) if objective else None,
   Efull=energy(z) if objective else None,gap=gap(y) if minimum else None,absolute_gap=energy(y)-optimum_energy if minimum else None,
   residual=residual(y) if objective else None,absolute_residual=norm(A@y-b) if objective else None,
   ideal_residual=residual(x) if objective else None,full_residual=residual(z) if objective else None,
   solution_error=error(y) if minimum else None,ideal_distance=norm(y-x),full_distance=norm(z-x),delta=delta,
   clips=count,mass_change=y.sum()-start,phase_still=int(delta==0)))
  rawfile.write((name+','+str(t)+','+','.join(map(str,raw[:,0]))+'\n').encode())
 final=pathdata[-1]
 coeff=bool(np.allclose(p['weights']/U,p['w'],rtol=0,atol=1e-14) and p['a']==quant(p['a'])/U)
 rho=max(abs(1-eta*(eig[1:] if singular else eig))) if not nonlinear else None
 summary.append(dict(id=name,group=g,work=work,split=c['split'],seed=c['seed'],pattern=c['pattern'],scale=c['scale'],
  mapping=p['mode'],representable=int(coeff),rho=rho,condition=eig[-1]/eig[int(singular)] if minimum else None,
  optimal_energy=optimum_energy if minimum else None,residual=final['residual'],gap=final['gap'],error=final['solution_error'],
  full_residual=final['full_residual'],ideal_residual=final['ideal_residual'],ideal_distance=final['ideal_distance'],full_distance=final['full_distance'],
  hit=int(success) if minimum else None,first_hit=first_hit,period=period,repeat=first_repeat,increases=up,
  stalls=stalls,false_stalls=false,clips=clips,input_clips=p['clips'],zero_weight=int(np.any((p['weights']==0)&(p['w']!=0))),
  peak=peak,minimum=lowest,mass_drift=drift,steps=cap,launches=cap*cost,cycles=clocks,bytes=traffic,
  array_us=clocks*.011765,runner_us=(clocks+5*cap*cost-4)*.011765,serial_bound_us=(clocks+5*cap*cost-4+1090*traffic)*.011765))
ledger=[];summary=[];pathdata=[]
(out/'packets').mkdir(exist_ok=True)
with gzip.GzipFile(str(out/'phases.csv.gz'),'wb',mtime=0) as rawfile:
 rawfile.write(('id,t,'+','.join(f'p{i}' for i in range(49))+'\n').encode())
 for c in manifest['cases']:
  name=c['id'];path=out/'packets'/(name+'.hex')
  row=dict(id=name,mode='UNSUPPORTED',reason='',words='',self_raw='',weights_raw='',sha256='')
  try:p=export(c,path)
  except ValueError as e:row['reason']=str(e)
  else:
   row.update(mode=p['mode'],words=' '.join(map(hex,p['ops'])),self_raw=p['raw'][0,1],weights_raw=' '.join(map(str,p['weights'])),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
   study(c,p,path)
  ledger.append(row)
dump('mapping-ledger.csv',ledger)
dump('convergence-results.csv',summary)
dump('trajectories.csv',pathdata)
print('frozen',len(ledger),'mapped',len(summary),'records',len(pathdata))
