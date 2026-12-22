from pathlib import Path
import hashlib,csv,collections
rows=[
('PASS','H01/H02 manifest checks and external P1/NER guard output matched','results/before.log results/after.log baseline/protected.sha256','Ferrite before after'),
('PASS','One matching 35T with explicit FTDI pair. Board family only. PCB revision unknown','results/probe.log qualification/R1.md','probe openFPGALoader 1.0.0'),
('BLOCKED','Missed H02 write sufficient digitally. Physical cause unobserved','results/reconstruction.log startup/hypotheses.csv','reconstruction Icarus'),
('PASS','Release allocation and gated RX defined. Zero epoch rejected','startup/CONTRACT.md profiles/H03-R/changes.diff physical/runner.py','R1 source review'),
('PASS','Digital progress and two resets only. No analog or board guarantee','results/earlyR.log results/unit2.log results/localstep.log results/conetest.log','Icarus Yosys 0.62+55'),
('PASS','Sampled 1044 cases and 1632 schedule replay plus maximum depth. No universal refinement','results/rreg.log results/full.log results/tracecheck.log results/proof2.log','Icarus Lean 4.19.0'),
('PASS','Signed R1 fits target. Small positive hold reviewed separately','results/review.log manifest/builds.sha256 results/bitR.log','Vivado 2025.2'),
('PASS','One exact approved load with matching STAT. Application identity unconfirmed','physical/raw/powered1.jsonl manifest/image.sha256','firstR openFPGALoader 1.0.0'),
('FAIL','Powered attempt 1 timed out. Remaining categories stopped','analysis/attempts.csv physical/diagnostic.jsonl','firstR diagnostic'),
('BLOCKED','No readable M or calibration and no physical program','results/firstR.log results/diagnostic.log','termios Python'),
('NOT RUN','No live benchmark after timeout','analysis/attempts.csv','physical stop'),
('PASS','Disjoint timing attribution from frozen traces including repeat 256','analysis/ledger.csv analysis/classes.txt experiments/CONTROLLER.md','pipe2 Icarus'),
('PASS','Digital C1 tested. Not adopted due to startup blocker','analysis/digital.csv results/trialC.log results/comparison.log','trialC Icarus'),
('NOT APPLICABLE','No adopted controller. Sampled C1 only','profiles/H03-C/changes.diff','digital only'),
('NOT APPLICABLE','No C implementation while reliability blocked','experiments/PLAN.md','no build'),
('NOT APPLICABLE','No C device campaign or authorization','experiments/PLAN.md','no programming'),
('NOT APPLICABLE','No measured C gain. Predicted and RTL savings only','analysis/digital.csv','simulation only'),
('PASS','Scoped digital replay and failed physical delivery. No second route claim','REPRODUCTION.md results/after.log results/compatibility.log','independent baseline and offline replay')]
with open('qualification/gates.csv','w') as f,open('STATUS.md','w') as g:
 w=csv.writer(f);w.writerow(['gate','status','rationale','evidence','sha256_ordered','run','parent','candidate'])
 print('# H03 qualification · partial\n\n|Gate|Status|Scope|Evidence|\n|---|---|---|---|',file=g)
 for i,(status,why,paths,tool) in enumerate(rows,1):
  dig=' '.join(hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths.split())
  w.writerow([f'G{i:02}',status,why,paths,dig,tool,'02afddf6a2500c557f26adb04ce35526da74c457','H03-R.r1' if i<13 or i==18 else 'C1-digital'])
  print(f'|G{i:02}|{status}|{why}|[record]({paths.split()[0]})|',file=g)
print(collections.Counter(r[0] for r in rows))
