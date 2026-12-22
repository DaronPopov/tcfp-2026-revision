"""Read audited rows only, spanning complete successful sessions."""
import csv,statistics,collections,math
from pathlib import Path
def read(n):return list(csv.DictReader(Path('analysis/'+n+'.csv').open()))
def stats(v):
 a=sorted(v)
 return len(a),a[0],statistics.median(a),a[math.ceil(.95*len(a))-1] if len(a)>=20 else None,a[-1]
sessions=read('startups')
print('failed attempts', [x['id'] for x in sessions if x['outcome']!='PASS'])
sessions=[x for x in sessions if x['outcome']=='PASS']
paired=read('paired')
replay=[x for x in paired if x['stratum']=='replay']
print('Attempts, successes by stratum and host-observed readiness ms (n,min,median,p95,max)')
for k in sorted({x['stratum'] for x in sessions}):
 print(k,stats([int(x['observed_ns'])/1e6 for x in sessions if x['stratum']==k]))
print('programs',len(paired),'commands',sum(int(x['retirements']) for x in paired))
assert len(replay)==1632 and sum(int(x['retirements']) for x in replay)==63646
print('distinct fixture IDs',len(set(x['fixture'] for x in replay)))
print('first 1000 corpus IDs',len(set(int(x['fixture']) for x in replay if int(x['fixture'])<1000)))
print('delta histogram',collections.Counter(int(x['difference']) for x in replay))
for field in ('ordinary_ns','M_ns'):print(field,stats([int(x[field]) for x in replay]))
with open('analysis/classes.csv','w') as f:
 w=csv.writer(f)
 w.writerow('family retirements n min_cycles median_cycles p95_cycles max_cycles'.split())
 for key in sorted(set((r['family'],r['retirements']) for r in replay)):
  w.writerow([*key,*stats([int(x['span']) for x in replay if (x['family'],x['retirements'])==key])])
print('longest',max((int(x['retirements']),int(x['span']),float(x['nominal_commands_s'])) for x in replay))
