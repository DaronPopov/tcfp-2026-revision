from pathlib import Path
import csv,hashlib
source=list(csv.DictReader(Path('../qualification/gates.csv').open()))
rows={
7:('PASS','profiles/H04-R2/changes.diff','Explicit conditioning of session state during lock settling. See README for necessary assumptions.'),
8:('PASS','results/full.log','Full digital replay plus scoped invariant2, local, early3, inject, status2 and words checks.'),
9:('PASS','results/review.txt','Image in manifest/image.sha256. Approval in approval.txt. STAT and D2 identity on powered start.'),
10:('PASS','physical/raw/powered1.jsonl','Twelve smoke executions with valid calibration followed by owner warm session.'),
11:('FAIL','physical/raw/cold1.jsonl','Cold signature contained six bytes. Stopped campaign. One powered and one warm succeeded. No campaign reconnect.'),
12:('PASS','diagnostic/results.txt','Separate approved post-failure replay only. Correctness and cycle comparison, no startup credit.'),
13:('BLOCKED','results/acceptance.log','Physical reliability prerequisite failed. No H04-C port.'),
14:('NOT RUN','campaign.md','No controller image.'),
15:('NOT RUN','campaign.md','No controller measurements.')}
with open('gates.csv','w') as f,open('STATUS.md','w') as md:
 w=csv.DictWriter(f,fieldnames=source[0].keys())
 w.writeheader()
 print('# R2 qualification\n\nID | Status | Scope\n---|---|---',file=md)
 for n,r in enumerate(source,1):
  if n in rows:
   state,p,why=rows[n]
   r.update(status=state,artifact=p,reason=why)
  else:r['artifact']='../'+r['artifact']
  r['sha256']=hashlib.sha256(Path(r['artifact']).read_bytes()).hexdigest()
  w.writerow(r)
  print(f"{r['id']} | {r['status']} | {r['reason']} [Evidence]({r['artifact']})",file=md)
