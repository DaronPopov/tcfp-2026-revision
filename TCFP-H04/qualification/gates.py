import csv,hashlib
from pathlib import Path
rows=[
('PASS','results/after.log','H01–03 and R01 external checks repeated against original references. Compare results/before.log.'),
('PASS','results/probe.log','A297 chain, explicit interface 01, owner confirmation and matched XDC. PCB revision unknown.'),
('PASS','analysis/recovered.csv','Exact H02 recovered after rejected first access and owner reset. Two calibrated sessions on one epoch.'),
('PASS','results/matrix.log','Original frame audits in analysis/recovery.py. Gate reversal experiment with injected zero.'),
('BLOCKED','fault-analysis/REPORT.md','H03 suppression sufficient digitally. No contemporaneous internal state observed.'),
('BLOCKED','physical/H02-first.jsonl','Allocation vulnerability demonstrated. Physical trigger unobserved.'),
('PASS','profiles/H04-R/changes.diff','Reliability-only design and contract review. Physical behavior evaluated separately.'),
('PASS','results/independent.log','Scoped digital replay. Ten-step and local SAT plus simulated progress, UART and negative controls. See earlyR, local, rreg and full logs.'),
('PASS','results/seal.txt','Routed image, approved SRAM load, STAT and profile response in physical/raw/powered1.jsonl.'),
('FAIL','physical/raw/powered1.jsonl','Working transport but status 48340400. Calibration blocked.'),
('FAIL','physical/warmcheck.jsonl','Powered attempt failed. Reopen and owner reset diagnostic only. No cold-power test.'),
('NOT RUN','physical/raw/powered1.jsonl','No H04-R computation admitted.'),
('BLOCKED','qualification/campaign.md','No reliable physical foundation for controller port.'),
('NOT RUN','qualification/campaign.md','No H04-C implementation or configuration.'),
('NOT RUN','qualification/campaign.md','No physical performance comparison for C.'),
('PASS','REPORT.md','Partial delivery only. Checksums in manifest/delivery.sha256. Hardware qualification remains open.')]
before,after=[Path(f'results/{i}.log').read_text().split('All protected bytes')[0].splitlines()[2:] for i in ('before','after')]
assert before==after
for name in ['before','after','probe','load02','reset02','repeat02','matrix','independent','earlyR','statusR','local','rreg','full','fit','bit','post']:
 assert Path('results/'+name+'.exit').read_text().strip()=='0'
with open('qualification/gates.csv','w') as f,open('STATUS.md','w') as md:
 w=csv.writer(f);w.writerow(['id','status','artifact','sha256','reason'])
 print('# H04 qualification\n\nGate | Status | Scope and evidence\n---|---|---',file=md)
 for i,(status,path,reason) in enumerate(rows,1):
  key=f'G{i:02d}'
  w.writerow([key,status,path,hashlib.sha256(Path(path).read_bytes()).hexdigest(),reason])
  print(f'{key} | {status} | {reason} [Evidence]({path})',file=md)
