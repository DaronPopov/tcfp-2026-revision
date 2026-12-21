"""Independent delivery accounting and link/claim checks, without rerunning benchmarks."""
import csv,gzip,json,hashlib,os,re,subprocess as sp,sys
from pathlib import Path
if not __debug__:sys.exit('Use assertions')
os.chdir(Path(__file__).resolve().parents[1])
def rows(p):
 with Path(p).open() as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def payload(p):return json.loads(Path(p).read_text())
q=Path('qualification');r=Path('research')
m=payload(r/'workload-manifest.json')
assert sha(r/'workload-manifest.json')=='a79dab9a4ee7cc213ed36fb32af727b60027563c66f9cdc93c592546f31fbe82'
ids={x['id'] for x in m['cases']}
ledger={x['id']:x for x in rows(r/'mapping-ledger.csv')}
ok={k for k,v in ledger.items() if v['mode']!='UNSUPPORTED'}
assert len(ids)==360 and ids==set(ledger) and len(ok)==327
v=rows(q/'convergence-results.csv')
assert len(v)==327 and {x['id'] for x in v}==ok
held=[x for x in v if x['split']=='held']
primary=[x for x in held if x['group']=='primary']
assert len(held)==120 and len(primary)==48
def meets(x):return float(x['residual'])<=.01 and float(x['gap'])<=.001
assert sum(map(meets,held))==58 and all(meets(x) and x['representable']=='1' for x in primary)
assert sum(x['period']=='2' for x in primary)==8
assert sum(int(x['false_stalls'])>0 for x in held)==29
assert all(int(x['hit'])==int(meets(x)) for x in v if x['hit']!='')
with gzip.open(r/'experiments/phases.csv.gz','rt') as f:
 states=list(csv.reader(f))[1:]
traces=rows(r/'experiments/trajectories.csv')
assert len(traces)==len(states)==327*97
for j,(s,t) in enumerate(zip(states,traces)):
 assert len(s)==51 and s[:2]==[t['id'],t['t']] and int(s[1])==j%97
 assert s[0]==v[j//97]['id']
 if j%97:
  assert max(abs(int(a)-int(b)) for a,b in zip(s[2:],states[j-1][2:]))==65536*float(t['delta'])
for x in rows(q/'mapped.csv'):
 assert x['status']=='MATCHED' and sha(r/'experiments/programs'/(x['case']+'.hex'))==ledger[x['case']]['sha256']
assert sum(int(x['committed_tiles']) for x in rows(q/'mapped.csv'))==103488
cycles=rows(q/'cycle-comparison.csv')
assert len(cycles)==544 and sum(int(x['edges']) for x in cycles)==34208
assert all(x['result']=='MATCHED' for x in cycles)
with gzip.open(q/'traces/edges.csv.gz','rb') as f:
 assert hashlib.sha256(f.read()).hexdigest()=='a1092d8a336c760607e46a162ae3925c7920cdd2cade30b6e8799462c212c3b4'
assert sha(q/'logs/rtl-run/functional.json')==sha(q/'manifests/NER02/functional.json')
for x in rows(q/'differential-results.csv'):
 assert (q/x['evidence']).is_file() and x['mismatch']==x['blocked']==x['not_run']=='0'
for x in rows(q/'acceptance-gates.csv'):
 assert (q/x['evidence']).is_file() and x['status']=='PASS'
for x in payload('knowledge/claims.json'):assert Path(x['evidence']).is_file()
files=sp.check_output(['git','ls-files'],text=True).splitlines()
for p in map(Path,files):
 if p.suffix not in ['.md','.html']:continue
 pattern=r'href="([^"]+)"' if p.suffix=='.html' else r'\]\(([^)]+)\)'
 for link in re.findall(pattern,p.read_text()):assert (p.parent/link).is_file(),(p,link)
manifest='qualification/manifests/delivery.sha256'
if manifest in files:
 assert set(files)-{manifest}=={line.split('  ',1)[1] for line in Path(manifest).read_text().splitlines()}
print('Verified case identities, all phase deltas, endpoints, evidence links and coverage')
