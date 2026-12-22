import csv,collections,statistics
from pathlib import Path
rows=list(csv.DictReader(open('analysis/matched.csv')))
assert len(rows)==1632
by=collections.defaultdict(list)
for r in rows:by[r['fixture']].append(r)
for i in (0,1,2,4,5,8,16,17,18,20,28,1043):
 z=by[str(i)]
 assert len({(r['R_cycles'],r['C_cycles']) for r in z})==1
 print(i,len(z),z[0]['family'],z[0]['R_cycles'],z[0]['C_cycles'])
for k in ['R_cycles','C_cycles']:
 print(k,sum(int(r[k]) for r in rows))
for p in ('','C/'):
 d=[r for r in csv.DictReader(open(p+'analysis/paired.csv')) if r['stratum']=='replay']
 print(p or 'R/', 'replay',len(d), 'distinct ids',len(set(r['fixture'] for r in d)), 'ordinary host ms',statistics.median(int(r['ordinary_ns']) for r in d)/1e6,'telemetry ms',statistics.median(int(r['M_ns']) for r in d)/1e6)
