# H04 qualification

Gate | Status | Scope and evidence
---|---|---
G01 | PASS | H01–03 and R01 external checks repeated against original references. Compare results/before.log. [Evidence](results/after.log)
G02 | PASS | A297 chain, explicit interface 01, owner confirmation and matched XDC. PCB revision unknown. [Evidence](results/probe.log)
G03 | PASS | Exact H02 recovered after rejected first access and owner reset. Two calibrated sessions on one epoch. [Evidence](analysis/recovered.csv)
G04 | PASS | Original frame audits in analysis/recovery.py. Gate reversal experiment with injected zero. [Evidence](results/matrix.log)
G05 | BLOCKED | H03 suppression sufficient digitally. No contemporaneous internal state observed. [Evidence](fault-analysis/REPORT.md)
G06 | BLOCKED | Allocation vulnerability demonstrated. Physical trigger unobserved. [Evidence](physical/H02-first.jsonl)
G07 | PASS | Reliability-only design and contract review. Physical behavior evaluated separately. [Evidence](profiles/H04-R/changes.diff)
G08 | PASS | Scoped digital replay. Ten-step and local SAT plus simulated progress, UART and negative controls. See earlyR, local, rreg and full logs. [Evidence](results/independent.log)
G09 | PASS | Routed image, approved SRAM load, STAT and profile response in physical/raw/powered1.jsonl. [Evidence](results/seal.txt)
G10 | FAIL | Working transport but status 48340400. Calibration blocked. [Evidence](physical/raw/powered1.jsonl)
G11 | FAIL | Powered attempt failed. Reopen and owner reset diagnostic only. No cold-power test. [Evidence](physical/warmcheck.jsonl)
G12 | NOT RUN | No H04-R computation admitted. [Evidence](physical/raw/powered1.jsonl)
G13 | BLOCKED | No reliable physical foundation for controller port. [Evidence](qualification/campaign.md)
G14 | NOT RUN | No H04-C implementation or configuration. [Evidence](qualification/campaign.md)
G15 | NOT RUN | No physical performance comparison for C. [Evidence](qualification/campaign.md)
G16 | PASS | Partial delivery only. Checksums in manifest/delivery.sha256. Hardware qualification remains open. [Evidence](REPORT.md)
