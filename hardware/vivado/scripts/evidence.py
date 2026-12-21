from pathlib import Path
import hashlib,csv,json,gzip,shutil
B=Path('build')
Q=Path('qualification')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(name,rows):
 with (Q/name).open('w') as f:csv.writer(f).writerows(rows)
sources=json.load(open('baseline/provenance.json'))['batch']
physical=json.load(open(B/'final/run.json'))['inputs']
assert len(sources)==37
for i in (1,2):
 m=json.load(open(B/f'legacy{i}/meta.json'))
 assert all(m['rtl'][s]==physical[s]==sha(Path(s)) for s in sources)
assert physical['tcfp_a200t_top.xdc']==sha(Path('tcfp_a200t_top.xdc'))
assert sha(B/'san/edges.csv')==sha(B/'diff1/edges.csv')
files=['directed#/mapped.out','switch#/switching.out','diff#/edges.csv','diff#/grid.dat','diff#/gridtrace.out','diff#/extras.out','diff#/host.trace','diff#/alternate.trace','diff#/rollover.trace','diff#/edges.trace','legacy#/results.txt','legacy#/formal.txt','mac#/mac.in','mac#/precision.out','packtools#/mapped.out','packmapping#/mapped.out','form#/capabilities.out']
rows=[['run1','run2','sha256_both']]
for name in files+[f'all#-{k}/mapped.out' for k in range(6)]:
 a,b=[B/name.replace('#',str(i)) for i in (1,2)]
 assert sha(a)==sha(b),name
 rows.append([a,b,sha(a)])
table('repeatability.csv',rows)
for i in (1,2):
 for name in [f'replay{i}.log',f'leg{i}.log',f'legacy{i}/formal.txt',f'legacy{i}/meta.json',f'legacy{i}/results.txt',f'packmapping{i}/results.csv',f'packtools{i}/results.csv',f'form{i}/capabilities.out']:
  p=B/name
  shutil.copy(p,Q/'logs'/name.replace('/','-'))
 assert (B/f'replay{i}.log').read_text().strip().endswith('PASS')
 assert (B/f'leg{i}.log').read_text().strip().endswith('PASS')
tr=Q/'traces';tr.mkdir(exist_ok=True)
for n in ['edges.csv','grid.dat']:(tr/(n+'.gz')).write_bytes(gzip.compress((B/'diff1'/n).read_bytes(),mtime=0))
data=[]
for j in range(6):
 p=B/f'all1-{j}'
 result=list(csv.reader((p/'results.csv').open()))
 assert sha(p/'results.csv')==sha(B/f'all2-{j}/results.csv')
 data+=result[1:]
 for k,line in enumerate(result[1:]):
  assert line[-1]=='MATCHED'
  assert sha(p/(line[0]+'.hex'))==sha(Path('research/evaluation/packets')/(line[0]+'.hex'))
  if line[0] in ('W01-084','W01-090','W01-064'):
   raw=(p/'mapped.out').read_text().split('begin ')[k+1]
   (tr/(line[0]+'.gz')).write_bytes(gzip.compress(raw.encode(),mtime=0))
assert len(set(r[0] for r in data))==len(data)==387
table('cycle-comparison.csv',[result[0]]+sorted(data))
print('Verified',len(data),'programs twice and all physical source identities')
