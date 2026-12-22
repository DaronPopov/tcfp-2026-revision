# P02 qualification · 20 PASS, 2 FAIL

Scope is synchronous digital cores with the [declared client](plan.md), one outstanding batch, ranked north/west and ring workloads. Commands and prerequisites are in the [offline guide](../../hardware/p02/README.md). File identities follow the [source seal](closure.sha256) and [delivery seal](../../manifests/p02.sha256). Paths in parentheses are relative to this folder. Historical evidence stays at its original revision.

|Gate|Status|Evidence, procedure and limits|
|---|---|---|
|G01|PASS|history.sh and git merge-base checked the chain to 260700d. Isolated research/p02. Plan records pre-edit digest and limits.|
|G02|PASS|2e46185 preregistration, forensics.sh on both sealed checkpoints, verify.sh P01 and A08 controls, design.md and summary.csv.|
|G03|PASS|paths.tcl inventories old2, old7, b12 and alt7. Input hold, rule output and internal paths separated. Falling-edge client assumption explicit in README.|
|G04|PASS|shell.sv, test.sv, stall.sv and directed.txt. Registered request and atomic persistent snapshot. One slot each.|
|G05|PASS|d63f5ce, tile.sv and core.sv. Two ordered clips then compare. Transaction lock excludes configuration change during flight. 10,000 unit trials.|
|G06|PASS|design.md cohort induction, publication checks and simultaneous input in unit.sv. Equal latency only. A collision mutant escaped as recorded in mutations.txt.|
|G07|PASS|check.sv, sat.txt, reset replay and error rejection. Empty frontier includes both stage-valid vectors. Fair take required for subsequent service.|
|G08|PASS|Ring replacements in 38-step SAT and cyclic simulation with global clear. No overlapping transactions or independently delayed link.|
|G09|PASS|formal/p02 build.sh and sat.sh, axioms.txt and verification.md. P01 18-step rerun, three new Lean statements, bounded side-two circuit check. Witnesses from simulation.|
|G10|PASS|verify.sh and directed.txt. 1,998 transactions per variant, 240 historical observation groups included. P01 controls repeated. 12 of 13 new mutations detected.|
|G11|PASS|analyze.py checks ledger.csv and summary.csv against per-edge simulation across both sizes, three rules, held-out seed 828 and both cadences.|
|G12|PASS|performance.md and ledger.csv. Local change enables preserved. 7-side B2 busy speedups over A08 exceed 8× in all three families. Receipt and write semantics differ.|
|G13|FAIL|B1 adds 32 clocks per trace. B2 large signed busy 265 vs 99. Every selected stream exceeded 120 percent of P01.|
|G14|PASS|route.sh b12 and b22. Vivado reports for resources, route, clock, DRC and CDC in each folder. No board-level I/O claim.|
|G15|PASS|b12/timing.rpt and repeat2/timing.rpt at 20 ns. Both checks positive in both runs.|
|G16|PASS|route.sh b27 then alt.sh alt7. All 18,696 final routable nets completed. See route.rpt, util.rpt and method.rpt.|
|G17|PASS|alt7/retry.rpt and timing.rpt at 11.765 ns. 22 ps setup and 142 ps hold, zero TNS/THS. First failed route retained.|
|G18|PASS|net.sh and compare.py, netlist.txt. Functional post-synthesis and routed transaction replay. Separate SDF pilot scope in verification.md. P01 Icarus limitation in library.txt.|
|G19|PASS|bench.sh, economics.py, CPU batches and budgets.csv. FIXED uses same shell and math, both sizes replayed, only side two routed. No serial adapter.|
|G20|FAIL|Best relative selected result 3305.965 ns vs 1230.125 ns signed, 16 versions. Zero host cost already misses.|
|G21|PASS|177f771 isolated replay and small reroute, checksums, registry, links.py and paper.sh. TR-016 rebuilt byte-identically. No independent large placement repeat.|
|G22|PASS|history.sh and original tree digest repeated. Diff limited to delivery and navigation. Local worktree only. Four historical H01 exceptions unchanged. No device access or remote write.|
