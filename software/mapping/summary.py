import csv, numpy as np, json, gzip
from pathlib import Path
R=Path('research')
def load(path):return {r['id']:r for r in csv.DictReader(open(path))}
old=load('build/old/convergence-results.csv')
new=load('research/evaluation/convergence-results.csv')
def save(name,rows):
 with (R/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def group(r):return 'stress' if r['split']=='stress' else r['group'] if r['work']=='W01' else r['work']
rows=[]
for k,v in new.items():
 a=old.get(k)
 if v['split']=='dev' and v['work']=='W01':continue
 def first(r):return int(r['first_hit'])*int(r['cycles'])//96 if r and int(r['first_hit'])>=0 else None
 rows.append(dict(id=k,family=group(v),old=first(a),new=first(v),oldResidual=a and a['residual'],newResidual=v['residual'],oldHit=a and a['hit'],newHit=v['hit']))
save('time-to-accuracy.csv',rows)
save('heldout-results.csv',[v for v in new.values() if v['work']=='W01' and v['split']=='held'])
for d in old,new:
 for g in ['all']+sorted(set(x['family'] for x in rows)):
  a=[r for r in d.values() if (r['work']=='W01' and r['split']=='held' if g=='all' else group(r)==g and (r['split']!='dev' or r['work']!='W01'))]
  if not a:continue
  m=[float(r['residual']) for r in a if r['residual']]
  print(g,len(a),sum(r['hit']=='1' for r in a),sum(int(r['false_stalls'])>0 for r in a),sum(r['period']=='2' for r in a),np.median(m) if m else '-',sum(x<=.0001 for x in m),max(float(r['mass_drift']) for r in a))
print('paired composed',[(x['old'],x['new']) for x in rows if x['family']=='composed'])
