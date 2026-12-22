import csv,hashlib
from pathlib import Path
old=Path('../TCFP-H05')
def sha(p):
 return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=list(csv.DictReader((old/'qualification/gates.csv').open()))
assert len(rows)==15
for r in rows:
 for item in r['artifact_sha256'].split():
  h,p=item.split('@',1)
  assert sha(old/p)==h,p
 r['artifact_sha256']=' '.join(h+'@../TCFP-H05/'+p for h,p in (s.split('@',1) for s in r['artifact_sha256'].split()))
 r['evidence']=' '.join('../TCFP-H05/'+p for p in r['evidence'].split())
def update(n,status,scope,paths):
 r=rows[n-1]
 assert r['gate']==f'G{n:02}'
 r.update(status=status,scope=scope)
 files=paths.split()
 r['evidence']=' '.join(files)
 r['artifact_sha256']+=' '+' '.join(sha(p)+'@'+p for p in files)
update(1,'PASS','Historical audit repeated after continuation. Sealed H05 checkpoint unchanged','C/results/preservation.log manifest/checkpoint.sha256')
update(13,'BLOCKED','Two powered, one cold and two reopen controls passed. Single warm reset not isolated. Epoch mismatch rejected, two-reset diagnostic passed','STARTUP.md C/physical/approvals.md C/manifest/tworeset.sha256 C/analysis/startups.csv C/analysis/passive.csv C/results/two.log C/physical/raw/tworeset.jsonl')
update(14,'PASS','Matched corpus and repeated prefix at fixed nominal clock. Full corpus within one session per profile. Startup qualification separate','C/physical/raw/replay.jsonl C/results/accepted.txt analysis/matched.csv analysis/distributions.csv analysis/check.txt C/manifest/candidate.sha256')
update(15,'PASS','Bounded archive and independent replay audit. No new timing corners. Last loaded C','C/results/preservation.log REPRODUCTION.md REPORT.md analysis/validate.py C/manifest/resume.sha256')
with open('qualification/gates.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with open('qualification/GATES.md','w') as f:
 print('# H05 continuation\n\nSee gates.csv for evidence and SHA-256. Historical scope retained for G02 through G12. G09 is bounded. G14 is a measurement result only.\n\n|Gate|Status|Scope|\n|---|---|---|',file=f)
 for r in rows:print('|{gate}|{status}|{scope}|'.format(**r),file=f)
