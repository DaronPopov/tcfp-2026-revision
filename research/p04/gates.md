# P04 · Qualification ledger

[Precommit](plan.md) 1f45fc4 · analysis 5c5fd4f · [exact commands](../../hardware/p04/README.md) · [assumptions](audit.md) · [delivery hashes](../../manifests/p04.sha256). Paths refer to this directory, archive members or hardware/p04 scripts. Status applies to the stated offline scope only.

|Gate|Status|Basis and limits|
|---|---|---|
|G01|PASS|history.sh and p03.sha256. Clean P03 parent, 2,943 regular files plus one symlink. Private main already equalled P03.|
|G02|PASS|Parent streams.csv, timing.csv and checks.tar.gz control.log. 197/165 clocks for leaf 311. Pooled counts across 33 histories. Frozen plan preceded power runs.|
|G03|PASS|help.txt, help.tcl, audit.md and pilot logs. Vivado and XSim 2025.2. Native SAIF, XML and text.|
|G04|PASS|P03 live.sv, oracle.py, window.py. Equivalent signed-byte inputs, Boolean computation, full interlocks and exposure.|
|G05|PASS|event2 archived P03 and early2 new-routes.csv, routes.tar.gz. Both meet 20 ns internally.|
|G06|PASS|P03 event7 and early7 plus repeat7 and earlyRepeat7. Both meet 11.765 ns. OOC peer caveats apply.|
|G07|PASS|traces.tar.gz logs and index.csv, validate.py. Every counted run passed same-run result checks. controls include 999 historical transactions per size and 1,452 original live frames per size per primary RTL.|
|G08|PASS|jobs, capture.tcl, index.csv and paired.py. Immediate, paced, retained idle, post-init, sink stalls and recovery. Reset preparation excluded.|
|G09|PASS|audit.py assertions, checks.tar.gz, power archive wrong.miss. Wrong hierarchy maps one net. Valid, take and clock probes plus invalid time units, duration, result count and TC.|
|G10|PASS|coverage.csv and report.py. All design nets in primary imports. 460,130 checked rates. Remaining names and tool-imposed clocks documented. RTL-only coverage below threshold.|
|G11|PASS|power.tar.gz, logs, windows.csv. Functional post-route matched workloads at verified common periods.|
|G12|PASS|Ten SDF windows per primary profile with successful backannotation. No comprehensive arc or multi-corner replay claim.|
|G13|PASS|XPE and report_power summaries, temperature, supplies, category and limited hierarchy views. Individual control blocks not uniquely attributable.|
|G14|PASS|offline.py and paired.py independently check report reconciliation and duration units. No idle per-result value.|
|G15|PASS|pairs.csv, README.md. Complete service, W2 cadence, idle dilution, held sink, cyclic loss and break-even.|
|G16|PASS|regimes.csv and pairs.csv. Three seeds, thermal checks, independent implementation repeat, partial RTL sensitivity and timed subset. No calibrated device-error estimate.|
|G17|FAIL|Dynamic objective. Leaf W1 event/early ratios 1.0222 small, 1.0203 large, both above 0.90. Timed activity also misses.|
|G18|FAIL|Total objective. Corresponding ratios 1.1921 and 1.1797. W2 reductions below 1% in both sizes.|
|G19|PASS|Same-strategy independent seven-side route per engine, identical functional bodies after headers. Three leaf comparisons identical at export precision. No independent seed distribution.|
|G20|PASS|Strong EARLY baseline throughout. Fixed sweep only secondary. No new RTL, CPU wattage or physical measurement.|
|G21|PASS|fresh.sh, checks.tar.gz reproduced subset, 222 report rows checked, independent chart and paper regeneration. See jobs.csv and delivery manifest.|
|G22|PASS|history.sh, parent seals and protected worktree verification. R02 2,106 original entries. Four H01 unavailable versions remain exceptions. Clean local-only handoff.|

Q04-EQUIV, Q04-TIME and Q04-ACTIVITY met for the post-route profiles. Q04-ROBUST supports repeatability of the negative screening decision in the tested scenarios. Q04-ENERGY-DYN and Q04-ENERGY-TOTAL failed. No physical inference or whole-RTL theorem. Historical P01 timing failures, P02 G13/G20 failures and 12-case timing prefix, earlier Icarus discrepancy, P03 early-stop/CPU losses and all physical debt remain.

The main ledger includes 36 timed process receipts. Maximum recorded peak RSS was 2,382,408 KiB. Heavy implementation runs were sequential. Some bounded simulator, control and report jobs overlapped. The first route file inventory probed routed.v, which P03 calls net.v. The actual historical manifests then verified. The original unqualified SAIF pilot, object selection failure, parameterized scope and RTL timescale errors remain in checks.tar.gz. The first parser assumed all designs had an engine/x bus. Event7 instead has tile x_reg storage. The corrected storage check admits either actual spelling and still requires simulation origin. No expected data were changed.
