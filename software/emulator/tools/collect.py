"""Package fresh logs, numeric data and reproducibility identities."""
from pathlib import Path
import json,csv,gzip,hashlib,shutil,sys,os
from collections import Counter
from statistics import median
root=Path(__file__).resolve().parents[1];os.chdir(root)
q=Path('qualification');b=Path('build');r=Path('research')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(a,d):
 d.parent.mkdir(parents=True,exist_ok=True)
 if d.exists():assert sha(a)==sha(d),d
 else:shutil.copyfile(a,d)
def zipfile(a,d):
 with gzip.GzipFile(str(d),'wb',mtime=0) as f:f.write(a.read_bytes())
for name in ['manifest.sha256','checkpoints.csv','timing-comparison.csv','utilization-comparison.csv','acceptance-gates.csv','test-results.csv','logs/shared/run.json','logs/final1-files/functional.json','logs/final1-files/meta.json']:
 copy(b/'base/qualification'/name,q/'manifests/NER02'/Path(name).name)
for name in ('functional.json','meta.json','hierarchy.json','results.txt','formal.txt','host.log','commands.log','allocator.log','serial.log','unit.log','limits.log','rollover.log','rollover131100.log','qos.log','affine.log','isolation.log','extended.log'):
 copy(b/'rtl'/name,q/'logs/rtl-run'/name)
for p in (b/'bounds').glob('*.log'):copy(p,q/'logs/rtl-run'/p.name)
for p in (b/'diff').glob('*.trace'):copy(p,q/'traces'/p.name)
for d in ['opt','debug']:
 for name in ('suite0','configure','compile','profile'):
  copy(b/d/(name+'.txt'),q/'logs'/d/(name+'.txt'))
copy(b/'opt/suite1.txt',q/'logs/opt/suite1.txt')
copy(b/'opt/input',q/'counterexamples/invalid-config.txt')
for j in (0,4,8):
 block=(b/'diff/grid.dat').read_text().splitlines()[j*50:(j+1)*50]
 block[0]=' '.join(block[0].split()[:-1])
 (q/'traces'/f'grid{j}.hex').write_text('\n'.join(block)+'\n')
 copy(b/'opt'/f'cycle{j}.txt',q/'traces'/f'cycle{j}.csv')
zipfile(b/'opt/edges0.csv',q/'traces/edges.csv.gz')
for p in [b/'diff/gridtrace.out',b/'diff/extras.out',b/'diff/grid.dat',b/'maps/mapped.out']:
 zipfile(p,q/'traces'/(p.name+'.gz'))
with (q/'manifests/generated.sha256').open('w') as f:
 for p in sorted([*list((b/'diff').glob('*.in')),b/'maps/mapped.in',b/'maps/mapped.out',b/'diff/extras.out',b/'diff/grid.dat',b/'diff/gridtrace.out',b/'opt/edges0.csv',b/'opt/edges1.csv',b/'debug/edges0.csv']):
  print(sha(p),p,sep='  ',file=f)
for p in (b/'results').iterdir():
 if p.is_file():copy(p,{'mapping-ledger.csv':r/p.name,'convergence-results.csv':q/p.name}.get(p.name,r/'experiments'/p.name))
for p in (b/'maps').glob('W*.hex'):copy(p,r/'experiments/programs'/p.name)
cycles={}
with (b/'opt/edges0.csv').open() as f:
 for row in csv.DictReader(f):
  v=cycles.setdefault(int(row['id']),[0,0,0,0])
  v[0]+=1;v[1]=int(row['count']);v[2]=int(row['status']);v[3]+=int(row['pulses']).bit_count()
with (q/'cycle-comparison.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['sequence','edges','steps','final_status','tile_pulses','result'])
 for i,v in cycles.items():w.writerow([i,*v,'MATCHED'])
print('cycles',len(cycles),sum(v[0] for v in cycles.values()))
sets=list(csv.DictReader((q/'convergence-results.csv').open()))
with (r/'experiments/groups.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['work','split','family','n','success','r_1e2','r_1e3','r_1e4','gap_1e2','gap_1e3','median_r','median_gap','increases','period1','period2','period_longer','false_fixed','clipping_cases','zero_weight'])
 for key in sorted({(x['work'],x['split'],x['group']) for x in sets}):
  v=[x for x in sets if (x['work'],x['split'],x['group'])==key]
  def values(k):return [float(x[k]) for x in v if x[k]!='']
  def num(k,p=lambda t:t>0):return sum(map(p,values(k))) if values(k) else ''
  w.writerow([*key,len(v),num('hit'),*[num('residual',lambda x:x<=t) for t in (.01,.001,.0001)],*[num('gap',lambda x:x<=t) for t in (.01,.001)],
   median(values('residual')) if values('residual') else '',median(values('gap')) if values('gap') else '',num('increases'),num('period',lambda x:x==1),num('period',lambda x:x==2),num('period',lambda x:x>2),num('false_stalls'),sum(int(x['clips'])+int(x['input_clips'])>0 for x in v),num('zero_weight')])
print(Counter(x['mapping'] for x in sets))
