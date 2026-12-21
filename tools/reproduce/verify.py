"""Read-only acceptance checks for R01. Run in the consolidation root."""
from integrity import *
import subprocess,re
if not __debug__:raise RuntimeError("Assertions required")
def read(p):return json.loads(P(p).read_text())
def rows(p):return list(csv.DictReader(P(p).open()))
idx=read('manifests/historical-index.json')
freeze={}
for label,item in idx.items():
 for fn in ['freeze','git','report','manifest']:
  if fn in item:assert sha(P(item[fn]))==item[fn+'SHA'],(label,fn)
 for x in rows(item['freeze']):
  if x['type']!='dir':freeze[label,x['relative']]=x
plan=rows('manifests/migration-map.csv')
assert len(plan)==len(freeze)
for x in plan:
 r=freeze.pop((x['origin'],x['relative']))
 assert x['sha256']==r['sha256'] and r['git']==x['revision']
 f=P(x['destination'])
 if x['action']=='copy':
  assert f.is_file() and not f.is_symlink() and f.stat().st_nlink==1 and sha(f)==r['sha256']
 else:assert f==P(r['original'])
print(len(plan),'paths covered exactly once')
release=read('manifests/releases.json')
for k,h in release['manifests'].items():assert sha(P('manifests')/k)==h
for k,h in release['pins'].items():assert sha(P('formal/TCFPFormal')/k)==h
assert release['lean']==sha(roots['ner06']/'lean-4.19.0-linux/bin/lean')
for pkg in read('formal/TCFPFormal/lake-manifest.json')['packages']:
 p=roots['ner06']/'project/.lake/packages'/pkg['name']
 assert subprocess.check_output(['git','-C',p,'rev-parse','HEAD'],text=True).strip()==pkg['rev']
print('release, toolchain and package commits match')
cl=rows('manifests/claims.csv')
assert len(set(x['ID'] for x in cl))==len(cl)
for x in cl:assert sha(P(x['locator']))==x['SHA256']
ds=read('formal/registry/declarations06.json')
assert ds[0]['revision']==release['formal']
D={x['id']:x for x in ds}
for x in ds:
 assert sha(P(x['source']))==x['sourceHash']
 assert hashlib.sha256(x['type'].encode()).hexdigest()==x['statementHash']
 assert all(i in D for i in x['dependencies'])
for key,v in read('formal/registry/equations.json').items():
 for r in v['authority']:
  assert all(D[r['id']][k]==val for k,val in r.items())
print(len(cl),'claims and',len(ds),'named declarations with valid equation links')
for f in [P(p) for p in ['README.md','CONTRIBUTING.md','STATUS.md','CHANGELOG.md','architecture/README.md','R01.md','formal/registry/README.md','research/archive/README.md']]:
 for to in re.findall(r'\]\(([^)]+)\)',f.read_text()):
  assert (f.parent/to.split('#')[0]).exists(),(f,to)
print('guide links resolve')
