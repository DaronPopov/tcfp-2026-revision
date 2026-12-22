# H03 qualification · partial

|Gate|Status|Scope|Evidence|
|---|---|---|---|
|G01|PASS|H01/H02 manifest checks and external P1/NER guard output matched|[record](results/before.log)|
|G02|PASS|One matching 35T with explicit FTDI pair. Board family only. PCB revision unknown|[record](results/probe.log)|
|G03|BLOCKED|Missed H02 write sufficient digitally. Physical cause unobserved|[record](results/reconstruction.log)|
|G04|PASS|Release allocation and gated RX defined. Zero epoch rejected|[record](startup/CONTRACT.md)|
|G05|PASS|Digital progress and two resets only. No analog or board guarantee|[record](results/earlyR.log)|
|G06|PASS|Sampled 1044 cases and 1632 schedule replay plus maximum depth. No universal refinement|[record](results/rreg.log)|
|G07|PASS|Signed R1 fits target. Small positive hold reviewed separately|[record](results/review.log)|
|G08|PASS|One exact approved load with matching STAT. Application identity unconfirmed|[record](physical/raw/powered1.jsonl)|
|G09|FAIL|Powered attempt 1 timed out. Remaining categories stopped|[record](analysis/attempts.csv)|
|G10|BLOCKED|No readable M or calibration and no physical program|[record](results/firstR.log)|
|G11|NOT RUN|No live benchmark after timeout|[record](analysis/attempts.csv)|
|G12|PASS|Disjoint timing attribution from frozen traces including repeat 256|[record](analysis/ledger.csv)|
|G13|PASS|Digital C1 tested. Not adopted due to startup blocker|[record](analysis/digital.csv)|
|G14|NOT APPLICABLE|No adopted controller. Sampled C1 only|[record](profiles/H03-C/changes.diff)|
|G15|NOT APPLICABLE|No C implementation while reliability blocked|[record](experiments/PLAN.md)|
|G16|NOT APPLICABLE|No C device campaign or authorization|[record](experiments/PLAN.md)|
|G17|NOT APPLICABLE|No measured C gain. Predicted and RTL savings only|[record](analysis/digital.csv)|
|G18|PASS|Scoped digital replay and failed physical delivery. No second route claim|[record](REPRODUCTION.md)|
