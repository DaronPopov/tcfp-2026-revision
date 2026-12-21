import hashlib,os,json,csv,sys
from pathlib import Path as P
roots={k:P(v) for k,v in json.loads(P(os.getenv('TCFP_ROOTS','research/archive/roots.json')).read_text()).items()}
def ner(i):return roots['NER-%02d'%i]
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def check():
 failed=[]
 def verify(f,base,rows=None):
  if rows is None:rows=[l.split(None,1) for l in f.read_text().splitlines() if l.strip()]
  for expected,rel in rows:
   p=base/rel
   if 'pre-resume' in str(f) and (not p.exists() or sha(p)!=expected):p=f.parent/p.name
   actual=sha(p) if p.is_file() else 'absent'
   if actual!=expected: failed.append([str(f),str(p),expected,actual])
  print(len(rows),f,'relative to',base)
 for i,paths in [(1,['SHA256SUMS','checkpoints.sha256']),(2,['manifest.sha256']),(3,['manifests/generated.sha256','manifests/delivery.sha256']),(4,['manifest.sha256'])]:
  for name in paths:verify(ner(i)/'qualification'/name,ner(i))
 verify(ner(3)/'qualification/manifests/NER02/manifest.sha256',ner(2))
 for i in (1,2,4):
  f=ner(i)/'baseline/manifest.csv'
  verify(f,roots['archive'],[(r['sha256'],r['path']) for r in csv.DictReader(f.open())])
  if i>1:
   for f in (ner(i)/'qualification').glob('checkpoints*.csv'):
    verify(f,ner(i),[(r['sha256'],r['file']) for r in csv.DictReader(f.open())])
 for i in (5,6):
  verify(ner(i)/'BASELINE_MANIFEST.sha256',ner(i).parent)
  verify(ner(i)/'artifacts.manifest',ner(i))
  verify(ner(i)/'results/closure',ner(4)/'build/final')
 verify(ner(6)/'results/pre-resume/manifest.sha256',ner(6))
 d=P((ner(6)/'results/implementation.log').read_text().splitlines()[1])
 verify(ner(6)/'results/implementation/checksums',roots['ner06']/d.name)
 for name in ('iv.log','xs.log'):
  print(name,sha(ner(6)/'results'/name))
 for row in failed:print('MISMATCH',*row)
 if failed:sys.exit(1)
 print('PASS')
if __name__=='__main__':check()
