from pathlib import Path
import csv, hashlib
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def add(i,status,scope,evidence):
 b='C/' if i>10 and i<15 else ''
 refs=evidence.split()
 paths=[b+'manifest/'+name+'.sha256' for name in ('candidate','R1','builds')]+[b+'physical/runner.py']
 if not b:paths+=['manifest/correction.sha256']
 paths+=refs
 obj=[f'G{i:02}',status,scope,Path(b+'manifest/image.sha256').read_text().split()[0] if i not in (1,2,3,4,15) else 'see linked identities',' '.join(refs),' '.join(sha(p)+'@'+p for p in paths)]
 rows.append(obj)
rows=[]
P='PASS'
add(1,P,'Manifest chain and Git records before and after','tools/freeze results/before.log results/after.log')
add(2,P,'Matched FTDI pair and device class only. PCB unknown','baseline/README.md physical/approval.md physical/raw/powered1.jsonl results/review.txt')
add(3,P,'Original chronology and new passive captures in observable windows only','startup/REPORT.md startup/windows.txt startup/returned.jsonl startup/powered.jsonl analysis/bursts.csv')
add(4,'BLOCKED','Source of historical prefix unresolved without pad or bridge evidence','startup/REPORT.md')
add(5,P,'Host isolation plus exact mode check. Same R2 payload','startup/CONTRACT.md results/payload.txt results/mode.log physical/raw/reopen1.jsonl')
add(6,P,'Scoped progress, negative controls and differential checks under modeled startup','formal/README.md results/proof.log results/boot.log results/idle.log results/inject.log results/full.log results/transport.txt results/local.log results/invariant.log')
add(7,P,'Signed nominal profile and exact approval','results/review.txt qualification/implementation.md physical/approval.md RECOVERY.md')
add(8,P,'12 smoke, calibrated first prefix','physical/raw/powered1.jsonl analysis/passive.csv')
add(9,P,'Reduced scope with corrected reconnect checks. Initial client failure retained. No clean legacy campaign','qualification/R.md analysis/startups.csv analysis/passive.csv physical/approval.md')
add(10,P,'Paired 1632 matched R executions','physical/raw/replay.jsonl analysis/comparison.csv results/accepted.txt')
add(11,P,'Differential retirement and sampled progress. Conditional schedule lemma','C/changes.diff C/CONTRACT.md C/results/review.txt C/results/negative.log C/results/full.log C/results/rwire.log C/analysis/digital.csv')
add(12,P,'C load and independent route checks. Identity by chain and observed behavior','C/physical/approval.md C/results/review.txt C/physical/raw/powered1.jsonl qualification/implementation.md')
add(13,'BLOCKED','One powered start passed. Warm observation aborted before confirmation. Remaining starts unrun','C/physical/pause.md C/analysis/startups.csv C/physical/raw/warm1.jsonl')
add(14,'BLOCKED','Physical smoke only. No repeated campaign or full C replay','C/analysis/smoke.csv C/analysis/paired.csv')
add(15,P,'Partial campaign archive and independent digital replay only. External caches required','results/independent.log C/results/independent.log results/after.log REPRODUCTION.md STATUS.md C/manifest/candidate.sha256 C/manifest/builds.sha256')
with open('qualification/gates.csv','w') as f:
 w=csv.writer(f);w.writerow('gate status scope bitstream evidence artifact_sha256'.split());w.writerows(rows)
with open('qualification/GATES.md','w') as f:
 print('# Qualification by declared scope\n\nSee gates.csv for file hashes and original evidence. G09 applies to the reduced, corrected procedure only. Original reconnect failed.\n\n|Gate|Status|Scope|\n|---|---|---|',file=f)
 for row in rows:print('|'+ '|'.join(row[:3])+'|',file=f)
