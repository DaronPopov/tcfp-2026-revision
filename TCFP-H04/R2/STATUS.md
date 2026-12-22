# R2 qualification

ID | Status | Scope
---|---|---
G01 | PASS | H01–03 and R01 external checks repeated against original references. Compare results/before.log. [Evidence](../results/after.log)
G02 | PASS | A297 chain, explicit interface 01, owner confirmation and matched XDC. PCB revision unknown. [Evidence](../results/probe.log)
G03 | PASS | Exact H02 recovered after rejected first access and owner reset. Two calibrated sessions on one epoch. [Evidence](../analysis/recovered.csv)
G04 | PASS | Original frame audits in analysis/recovery.py. Gate reversal experiment with injected zero. [Evidence](../results/matrix.log)
G05 | BLOCKED | H03 suppression sufficient digitally. No contemporaneous internal state observed. [Evidence](../fault-analysis/REPORT.md)
G06 | BLOCKED | Allocation vulnerability demonstrated. Physical trigger unobserved. [Evidence](../physical/H02-first.jsonl)
G07 | PASS | Explicit conditioning of session state during lock settling. See README for necessary assumptions. [Evidence](profiles/H04-R2/changes.diff)
G08 | PASS | Full digital replay plus scoped invariant2, local, early3, inject, status2 and words checks. [Evidence](results/full.log)
G09 | PASS | Image in manifest/image.sha256. Approval in approval.txt. STAT and D2 identity on powered start. [Evidence](results/review.txt)
G10 | PASS | Twelve smoke executions with valid calibration followed by owner warm session. [Evidence](physical/raw/powered1.jsonl)
G11 | FAIL | Cold signature contained six bytes. Stopped campaign. One powered and one warm succeeded. No campaign reconnect. [Evidence](physical/raw/cold1.jsonl)
G12 | PASS | Separate approved post-failure replay only. Correctness and cycle comparison, no startup credit. [Evidence](diagnostic/results.txt)
G13 | BLOCKED | Physical reliability prerequisite failed. No H04-C port. [Evidence](results/acceptance.log)
G14 | NOT RUN | No controller image. [Evidence](campaign.md)
G15 | NOT RUN | No controller measurements. [Evidence](campaign.md)
G16 | PASS | Partial delivery only. Checksums in manifest/delivery.sha256. Hardware qualification remains open. [Evidence](../REPORT.md)
