"""Generate independent families before measurement. No performance-dependent selection."""
import json
from pathlib import Path
cases=[]
def add(w,i,group,params,scale,split="evaluation"):
 cases.append(dict(id=f'{w}-{i:03}',work=w,index=i,group=group,split=split,
  seed=303000+len(cases),pattern=['impulse','smooth','signed'][i//2%3],init=['zero','signed'][i%2],
  scale=scale,coeff=params))
for i in range(180):
 j=i//6%10
 g,p,s=[
 ('primary',[4,1,1,.125],128),('primary',[5,1,.5,.125],512),
 ('primary',[2,1,2,.125],256),('primary',[2,1,1,.25/3],512),
 ('small',[4,1,1,.125],.25),('composed',[4,1,1,.0625],128),
 ('rounded',[3,1,1,1/7],32),('near',[4,1,1,.165],64),
 ('unstable',[4,1,1,.25],64),('poor',[.01,1,1,1/4.01],2)][j]
 # Fourth representable Jacobi variant
 if j==3:p=[6,.5,.5,.125]
 add('W01',i,g,p,s,'dev' if i<60 else 'held')
for i in range(48):
 g,p=[('singular',[0,1,1,.25]),('damped',[0,1,1,.125]),('screened',[4,1,1,.125]),('incompatible',[0,1,1,.25])][i//6%4]
 add('W02',i,g,p,64)
 add('W03',i,'heat',[0,1,1,[.25,.125,.07,.3][i//6%4]],16 if i%3 else .125)
 add('W04',i,'recurrent',[0,1,1,[-.5,-.25,.125,.25,.375,.5][i//6%6]],1)
for i in range(6):add('W05',i,'box',[4,1,1,.125],1)
for i in range(30):
 g=['dense','heterogeneous','Dirichlet','long-range','reduction','indefinite','overflow','zero-weight','small-scale','unstable'][i//3]
 add('W06',i,g,{'indefinite':[-4,1,1,.25],'zero-weight':[30,.5,.5,1/32],'unstable':[4,1,1,.375]}.get(g,[4,1,1,.125]),dict(overflow=400000).get(g,.001 if g=='small-scale' else 64))
Path('research/workload-manifest.json').write_text(json.dumps(dict(cap=96,seed=303000,cases=cases),indent=1)+'\n')
