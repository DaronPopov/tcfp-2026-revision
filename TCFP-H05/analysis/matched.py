"""Cross-check paired replay samples and independent repeated sessions."""
from pathlib import Path
import csv,statistics,math,collections
def data(base):
 return list(csv.DictReader(open(base+'analysis/paired.csv')))
def dist(a):
 a=sorted(a)
 return [len(a),min(a),statistics.median(a),a[math.ceil(len(a)*.95)-1] if len(a)>=20 else None,max(a)]
def signature(row):
 return tuple(row[k] for k in 'program_hash load_hash output_hash fixture retirements active family'.split())
def ops(base):
 return {r['sample']:r['opcode'] for r in csv.DictReader(open(base+'analysis/commands.csv')) if r['session']=='replay' and r['index']=='0'}
r=data('');c=data('C/')
assert ops('')==ops('C/')
first=ops('')
for s in [r,c]:
 repeats=[x for x in s if x['fixture']=='0']
 assert len({signature(x)+(x['span'],) for x in repeats})==1
 print('prefix sessions',sorted(set(x['session'] for x in repeats)))
def replay(s):return [x for x in s if x['session']=='replay']
groups=collections.defaultdict(list)
with open('analysis/matched.csv','w') as out:
 w=csv.writer(out)
 w.writerow('sample fixture family N R_cycles C_cycles saved reduction_pct ratio gain_pct R_rate C_rate R_ns C_ns'.split())
 for a,b in zip(replay(r),replay(c),strict=True):
  assert signature(a)==signature(b) and a['sample']==b['sample']
  x,y,n=map(int,[a['span'],b['span'],a['retirements']])
  assert x-y==n-1 and int(a['B_F'])-int(b['B_F'])==n-1
  w.writerow([a['sample'],a['fixture'],a['family'],n,x,y,x-y,100*(x-y)/x,x/y,100*(x-y)/y,n*50e6/x,n*50e6/y,20*x,20*y])
  groups[(a['family'],n,first[a['sample']])].append((x,y))
with open('analysis/distributions.csv','w') as out:
 w=csv.writer(out);w.writerow('family N first_opcode n minR medianR p95R maxR minC medianC p95C maxC'.split())
 for k,v in sorted(groups.items()):
  u,z=map(dist,zip(*v))
  w.writerow([*k,*u,*z[1:]])
  if k[0] in ('alu','prefix','broadcast','row','prefix0x256'):print(k,u,z)
