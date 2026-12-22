from pathlib import Path
import csv,json
def get(root):
 p=Path(root)
 rows=[x for x in csv.DictReader((p/'analysis/paired.csv').open()) if x['session']=='powered1']
 traffic=[(r['sample'],r['packet'],r.get('tx'),r.get('rx')) for r in map(json.loads,(p/'physical/raw/powered1.jsonl').open()) if r.get('sample',0)>0 and r.get('packet',8)<6]
 return rows,traffic
r,t=get(Path.home()/'TCFP-H05');c,v=get('.')
assert len(r)==len(c)==12 and t==v and len(t)==144
with open('analysis/smoke.csv','w') as f:
 w=csv.writer(f);w.writerow('fixture family N R C R_BF_model C_BF_model reduction_pct gain_pct'.split())
 for a,b in zip(r,c,strict=True):
  assert all(a[k]==b[k] for k in 'fixture family program_hash load_hash output_hash active retirements'.split())
  x,y,n=map(int,[a['span'],b['span'],b['retirements']])
  assert x-y==n-1
  w.writerow([b['fixture'],b['family'],n,x,y,x+4,y+4,100*(x-y)/x,100*(x-y)/y])
