from pathlib import Path
import csv,numpy as np
R=Path('research')
def load(p):return {a['id']:a for a in csv.DictReader(open(p/'convergence-results.csv'))}
a=load(Path('build/old'));b=load(R/'evaluation')
with (R/'paired-family.csv').open('w') as f:
 w=csv.writer(f);w.writerow('family n oldHit newHit oldMedian modelFullOldSequenceMedian newMedian improved equal worse falseOld falseNew'.split())
 for group in ('primary','composed','near','poor','rounded','small','unstable'):
  k=[i for i,r in a.items() if r['work']=='W01' and r['split']=='held' and r['group']==group]
  def values(d,key):return np.array([float(d[i][key]) for i in k])
  x=values(a,'residual');y=values(b,'residual')
  w.writerow([group,len(k),*(int(values(d,'hit').sum()) for d in [a,b]),np.median(x),np.median(values(a,'full_residual')),np.median(y),sum(x>y),sum(x==y),sum(x<y),*(sum(values(d,'false_stalls')>0) for d in [a,b])])
with (R/'diagnostics.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['id','min_residual','iteration','residual_at_96','joint_first_cycles','bytes','host_selected'])
 best={}
 for r in csv.DictReader(open(R/'evaluation/trajectories.csv')):
  if r['residual']:
   i=r['id'];best[i]=min(best.get(i,(np.inf,0)),(float(r['residual']),int(r['t'])))
 for i,v in best.items():
  r=b[i];w.writerow([i,*v,r['residual'],int(r['first_hit'])*int(r['cycles'])//96 if r['hit']=='1' or int(r['first_hit'])>=0 else '',r['bytes'],'no'])
