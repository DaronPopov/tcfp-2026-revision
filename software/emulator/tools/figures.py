from pathlib import Path
import json,csv,gzip,os
from collections import defaultdict
from statistics import median
root=Path(__file__).resolve().parents[1];os.chdir(root)
r=Path('research');q=Path('qualification')
def rows(path):return list(csv.DictReader(path.open()))
selected=['W01-064','W01-060','W01-084','W01-090','W01-096','W01-102','W01-108','W01-114','W02-000','W02-006','W03-000','W04-000','W06-018','W06-021']
cases={c['id']:c for c in json.loads((r/'workload-manifest.json').read_text())['cases']}
summary=rows(q/'convergence-results.csv')
detail={k:dict(info=cases[k],trace=[],tiles=[],result=next(a for a in summary if a['id']==k)) for k in selected}
for row in rows(r/'experiments/trajectories.csv'):
 if row['id'] in detail:detail[row['id']]['trace'].append({k:float(v) if v else None for k,v in row.items() if k!='id'})
with gzip.open(r/'experiments/phases.csv.gz','rt') as f:
 for line in f:
  k,t,*x=line.split(',')
  if k in detail:detail[k]['tiles'].append(list(map(int,x)))
groups=defaultdict(list)
for x in summary:
 if x['split']=='held':groups[tuple(cases[x['id']]['coeff'])+(x['scale'],)].append(x)
heat=[]
for g,v in groups.items():
 cols=[median(float(x[k]) for x in v) for k in ('ideal_residual','full_residual','residual')]
 heat.append([v[0]['id'],*map(float,g),*cols,sum(int(x['hit']) for x in v)])
timing=[[x['method'],float(x['median_us_per_problem'])] for x in rows(q/'benchmark-results.csv') if x['side']=='7' and x['batch']=='1']
timing+=[['GPU '+x['mode'],float(x['median_us_problem'])] for x in rows(q/'gpu.csv') if x['batch']=='1']
timing+=[['FPGA array model',float(detail['W01-064']['result']['array_us'])],['FPGA runner model',float(detail['W01-064']['result']['runner_us'])],['FPGA + link model',float(detail['W01-064']['result']['serial_bound_us'])]]
data=json.dumps(dict(detail=detail,heat=heat,timing=timing),separators=(',',':'),allow_nan=False)
(r/'figures/report.html').write_text(Path('tools/report.template').read_text().replace('DATA_HERE',data))
