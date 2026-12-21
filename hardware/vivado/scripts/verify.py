"""Read-only verification of the two protected repositories and the local delivery."""
import csv,hashlib,subprocess as sp,sys
from pathlib import Path
if not __debug__:sys.exit("Assertions required")
root=Path(__file__).resolve().parents[1]
def git(p,*args):
 return sp.check_output(['git','--no-optional-locks','-C',p,*args]).decode().strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(base,manifest):
 rows=(base/manifest).read_text().splitlines()
 for line in rows:
  h,name=line.split(None,1)
  assert sha(base/name)==h,name
 print(base.name,manifest,len(rows))
a=root.parent/'archive'
b=root.parent/'NER-01'
for path,pin in [(a,'f74fd4286b1052f68beb39518028aeaa761ef90d'),(b,'b0ad6960632a20ecd70643bafe977c501dd10574')]:
 assert git(path,'rev-parse','HEAD')==pin and not git(path,'status','--porcelain','-uall')
 print(path,pin,'clean')
rows=list(csv.DictReader((root/'baseline/manifest.csv').open()))
assert len(rows)==45 and set(git(a,'ls-files').splitlines())=={r['path'] for r in rows}
for r in rows:
 p=a/r['path']
 assert sha(p)==r['sha256'] and git(a,'rev-parse','HEAD:'+r['path'])==r['blob'] and p.stat().st_size==int(r['bytes']),p
print('archive verified',len(rows))
check(b,'qualification/SHA256SUMS')
check(b,'qualification/checkpoints.sha256')
if (root/'qualification/manifest.sha256').exists():check(root,'qualification/manifest.sha256')
q=root/'qualification'
import json,re
def rows(name):
 with (q/name).open() as stream:return list(csv.DictReader(stream))
for row in rows('test-results.csv'):
 assert (q/'traces'/row['evidence']).is_file()
 assert int(row['attempted'])==int(row['passed'])+int(row['failed'])+int(row['unsupported'])
 assert not any(int(row[x]) for x in ('failed','blocked','not_run'))
 assert row['id']=='T10-ideal' or not int(row['unsupported'])
for row in rows('acceptance-gates.csv'):
 assert (q/row['evidence']).is_file()
for row in rows('defect-to-test.csv'):
 for rev in (row['commit'],row['additional']):
  if rev:git(root,'rev-parse','--verify',rev+'^{commit}')
for name in ['timing-comparison.csv','utilization-comparison.csv']:
 for row in rows(name):
  if row['report']=='unavailable':
   assert row['stage']=='synthesis' and row['resource']=='Slice' and not row['used']
   continue
  assert (root/row['report']).is_file(),row
for name in ['final1','final2']:
 f=q/'logs'/(name+'-files')
 assert (f/'functional.json').read_bytes()==(q/'logs/final1-files/functional.json').read_bytes()
 assert (q/'logs'/name).read_text().endswith('exit=0\n')
 assert len(json.loads((f/'functional.json').read_text()))==49
for row in rows('checkpoints.csv'):
 f=root/row['file']
 if f.exists():assert sha(f)==row['sha256']
 else:print('Ignored checkpoint absent',f)
d=q/'logs/shared'
run=json.loads((d/'run.json').read_text())
assert run['exit']==0 and run['revision']=='e77d55f6c67aa5a01de40bd02d9536b64514a9d9'
inputs=json.loads((q/'logs/final1-files/meta.json').read_text())['rtl']
assert len(inputs)==37
for k,h in run['inputs'].items():
 assert sha(d/'report.tcl' if k=='scripts/report.tcl' else root/k)==h
 if k.startswith('rtl/'):assert inputs[k]==h
for name,h in run['outputs'].items():
 if name.endswith('.rpt'):assert sha(d/name)==h
timing=(d/'timing_summary.rpt').read_text()
assert '11.765' in timing
values=list(map(float,timing.split('WNS(ns)',1)[1].splitlines()[2].split()))
for i in [0,4,8]:assert values[i]>=0 and values[i+1:i+3]==[0,0]
assert 'unconstrained_internal_endpoints (0)' in timing
routes=(d/'routes.rpt').read_text()
assert re.search(r'routing errors\.+ : +0 :',routes)
assert re.search(r'fully routed nets\.+ : +204470 :',routes)
for row in rows('utilization-comparison.csv'):
 if row['origin']=='shared':assert float(row['used'])<=float(row['available'])
print('Verified result references, committed input identities, routed resources and internal timing')
