from pathlib import Path
import csv,json,collections
base=Path.home()/'TCFP-H02'
cases=json.loads((base/'algorithms/2.json').read_text())
group=collections.defaultdict(list)
for row in csv.DictReader(open('experiments/pipeline.csv')):
 group[int(row['id'])].append({k:int(v,16 if k in ('mask','completed') else 10) for k,v in row.items()})
stats=collections.Counter()
with open('analysis/ledger.csv','w') as f:
 w=csv.writer(f);w.writerow('fixture command opcode iterations I S P_first P_last D front tile barrier gap_after'.split())
 for n,c in enumerate(cases):
  r=group[n]
  assert all(y['t']==x['t']+1 for x,y in zip(r,r[1:]))
  start=[i for i,x in enumerate(r) if x['I']]
  end=[i for i,x in enumerate(r) if x['D']]
  assert start[0]==3 and end[-1]==len(r)-2
  assert [x['runner'] for x in r[:3]]==[1,2,3]
  for j,(i,d,m) in enumerate(zip(start,end,c['steps'],strict=True)):
   pulses=[k for k in range(i,d) if r[k]['mask']]
   s=i+9
   assert r[i+1]['couple'] and r[i+8]['couple_done'] and r[s]['S']
   assert pulses[-1]+2==d and d-i==m[0]
   mask=0
   for k in pulses:
    assert not mask&r[k]['mask']
    mask|=r[k]['mask']
   assert mask==15
   gap=0 if j==len(start)-1 else start[j+1]-d
   if gap:assert gap==4 and [x['runner'] for x in r[d+1:d+4]]==[1,2,3]
   stats[(r[i]['opcode'],r[i]['iterations'],d-i,pulses[-1]-pulses[0])]+=1
   w.writerow([n,j,r[i]['opcode'],r[i]['iterations'],*[r[k]['t'] for k in (i,s,pulses[0],pulses[-1],d)],9,d-i-11,2,gap])
print('opcode, iterations, elapsed, skew -> count',stats)
print('long',len(group[1043]),sum(x[0] for x in cases[1043]['steps']))
