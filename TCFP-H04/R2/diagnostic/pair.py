"""Direct H02 comparison with raw replay bytes and digital trace."""
from pathlib import Path
import json,csv,hashlib,collections
def read(p):return list(csv.DictReader(Path(p).open()))
def group(p):
 dd=collections.defaultdict(list)
 for r in map(json.loads,p.open()):
  if r.get('sample',0)>0 and r.get('packet',9)<6:
   dd[r['sample']].append((r['packet'],r.get('tx'),r.get('rx')))
 return list(dd.values())
root=Path.home()
old=root/'TCFP-H02/verification/physical'
hist=group(old/'1797884510315620071-test32.jsonl')+group(old/'1797884548487810216-test1600.jsonl')
new=group(Path('diagnostic/raw/replay.jsonl'))
assert len(hist)==1632 and hist==new and all(len(x)==12 for x in hist)
paired=read('diagnostic/analysis/paired.csv')
h03=read(root/'TCFP-H03/analysis/digital.csv')
recovered=read('../analysis/recovered.csv')
spans=[]
for row in Path('results/full.trace').open():
 k,t,*_=row.split()
 if k=='B':first=None
 if k=='I' and first is None:first=int(t)
 if k=='D':end=int(t)
 if k=='F':spans.append(end-first)
assert len(spans)==1633
with open('diagnostic/analysis/comparison.csv','w') as f:
 w=csv.writer(f)
 w.writerow('sample fixture family commands H02_phys H02_recovered_reset H02_recovered_reopen R2_sim R2_phys model H03C_sim H04C_phys'.split())
 for r,s in zip(paired,spans[:-1],strict=True):
  i=int(r['fixture'])
  assert s==int(r['span'])==int(r['H02'])==int(r['predicted'])
  old=[int(recovered[q+i]['H02_physical']) for q in (0,32)] if i<32 else [None,None]
  assert i>=32 or old==[s,s]
  w.writerow([r['sample'],i,r['family'],r['retirements'],r['H02'],*old,s,r['span'],r['predicted'],h03[i]['C_I_D'],None])
print('Six ordinary request/reply pairs match H02 in order for all 1632 executions. Simulation, physical and model spans agree.')
print('Distinct complete ordinary packet sequences',len(set(map(tuple,hist))))
