# P01 qualification and checkpoint ledger

A08 final 4f8f3934089965f770c0148dd8d5ea31b3321deb → [contract](contract.md) 652e85c1a3d07d937c86acbd629d15fa4691dba3 → implementation cd15ae4afe171a17a84da90ad4d1e4dd79cd48cf. Final evidence indexed by [seal](../../manifests/p01.sha256), resolvable with git log -1 -- manifests/p01.sha256. [Exact commands](../../hardware/p01/README.md) · [Results](README.md) · [TR-015](../../docs/pdf/TR-015.pdf).

|Gate|Status|Evidence and limit|
|---|---|---|
|G01|PASS|Phase 0. [Inventory digest](contract.md), 2,412 files and unchanged symlink. Verified linear anchor ancestry, separate worktree. A07 private remote.|
|G02|PASS|[History](history.txt). A08 verify.sh matched legacy controls, 384 versions, 2,040 retirements, 79,440 receipts. [Replayed CPU and movement](cpu/cost.csv). Synthetic streams fixed before RTL.|
|G03|PASS|Phase 1. [v1](contract.md) and [independent graph and event paths](../../hardware/p01/model.py). Public pins and reset in core.sv.|
|G04|PASS|Phase 2. [Unit bench](../../hardware/p01/unit.sv) 10,000 signed trials including repeated pending and stationary evaluations. Both sizes synthesized.|
|G05|PASS|Phases 3–4. [Registered network](../../hardware/p01/core.sv) for sides 2 and 7. No internal queues or host rounds.|
|G06|PASS|[Invariant](../../formal/p01/Local.lean), [transaction bench](../../hardware/p01/test.sv). Always-ready fanout. Stalls 0–2 tested. FIFO, independent link stalls and delayed packets inapplicable.|
|G07|PASS|Pending implies outstanding work, empty edge drain and conditional progress as in [argument](README.md). Invalid output held until drain. Watchdog failure path inspected, no induced stuck circuit.|
|G08|PASS|[Ring SAT harness](../../formal/p01/check.sv), [events](events.csv). Rebuild includes five held-out deletion batches per side. No buffered old epoch.|
|G09|PASS|[RTL](../../hardware/p01/tile.sv), oracle and A08 final phases agree. Signed 32-bit ordered clip, no fractional weight operation.|
|G10|PASS|[Lean dependencies](axioms.txt), [SAT result](sat.txt), [formal commands](../../formal/p01/sat.sh). Eighteen states, synchronous clock, initial t=0 and required first reset. Concrete covers via nonempty simulation traces. No inductive whole-network proof.|
|G11|PASS|[Nine detected mutations](mutations.txt), [retained issues](initial-failures.md). Reset during work, invalid Boolean, stale epoch, wrap past version 255, no internal stalls. Arbitrary packet corruption outside bus contract.|
|G12|PASS|[2×2](log2) 999 transactions, 96 A08 versions before cadence duplication.|
|G13|PASS|[7×7](log7) same coverage. Each size adds three 301-version stress sequences, seed 101. [Audit](../../hardware/p01/audit.py) verifies 240 historical observation groups across sizes.|
|G14|PASS|[Counters](events.csv). Q-LOCAL met. All simulation masks checked including unchanged evaluations. No inference of power or clock-tree savings.|
|G15|FAIL|[2×2 timing](route2/timing.rpt) at 20 ns. Routing finished. Input hold fails.|
|G16|FAIL|[7×7 timing](route7/timing.rpt) at 11.765 ns. Routing finished. Setup and hold fail including [internal setup](route7/internal.rpt).|
|G17|PASS|Routed functional XSim [2](route2/pilot.txt) and [7](route7/pilot.txt) match all P rows in log2 and log7. No SDF or timing corners run. Secondary Icarus unisims failure retained.|
|G18|PASS|Phase 6. [Paired analysis](results.csv) with response drain, measured native distributions, analytic stencil and idealized I/O. Physical integration and energy untested.|
|G19|PASS|Q-IMPROVE. All three 7×7 cases exceed 2× in clocks at both cadences. Even the single-changed-input subsets use 73/4606, 182/2401 and 104/4214 application writes versus legacy receipts.|
|G20|BLOCKED|Q-COMPETE needs routed timing. Neither passes. Ideal target-period serialized service also misses all held-out CPU medians.|
|G21|PASS|Phase 7. Fresh git archive of implementation passed verify.sh including Lean, SAT, all datasets and generated variant. Paper twice byte-identical, four pages. Relative link and seal checks.|
|G22|PASS|Historical exports repeated. No changes to prior records, images, manifests or source. Only current navigation updated. Local commits, no remote write or device operation.|

## Implementation review

Vivado 2025.2 build 6299465, default synthesis and implementation strategies and tool-default seed, no retiming exceptions. Standard single clock, no declared asynchronous crossing. Peer arrival assumption 0–1 ns. No unconstrained internal endpoints in either timing report. Unplaced OOC ports and absent HD.CLK_SRC trigger Route 35-198/197, so I/O timing is provisional. CFGBVS-1 reflects absent board configuration properties. No constraints were relaxed. Methodology reports zero checks on 2 and 458 large setup warnings on 7. Cached reports omit the host line and normalize whitespace. Each raw.sha256 lists original report and scratch output hashes before separate internal analysis.

|Profile|Fully routed / required|LUT / FF|DSP / BRAM|WNS / TNS ns|WHS / THS ns|Largest fanout|
|---|---:|---:|---:|---:|---:|---:|
|[A2](route2/util.rpt)|893 / 893|651 / 287|0 / 0|3.778 / 0|−0.502 / −54.138|141|
|[A7](route7/util.rpt)|10173 / 10173|7799 / 3257|0 / 0|−5.013 / −1979.944|−0.502 / −560.349|1675|

Worst setup reaches meta from rule. Worst hold reaches bias from values. The separate min/max worst register path on side two is hold +0.205 ns. On side seven it is setup −2.542 ns from rule to pending, 30 logic levels with 6.091 ns logic and 8.209 ns routing. Debug pins are included. Removing them alone has no demonstrated timing remedy. The [legacy profiles](../bounds/decision.md) used 11,605 LUT and 52 DSP on H05-C and 112,636 LUT and 637 DSP on A200T. They include much more functionality. No equal-function area comparison or alternate clock claim.

## Execution budget and deviations

Linux x86-64 i7-11700, Python 3.14.4, Icarus 12, Lean 4.19.0 and cached project Mathlib, Yosys 0.62+55 ac96f318e. Phases 1–5 used the same development tree. Route jobs were sequential under two Vivado threads and 24 GiB virtual limit. Lightweight checks and the 2×2 functional pilot overlapped the 7×7 implementation, a deviation from the initial single-job wording. CPU timing preceded implementation. First Tcl failure is retained in the failure register. Final GNU time elapsed / peak RSS was 37.84 s / 2,286,020 KiB and 318.65 s / 2,747,356 KiB. Fresh verifier 44.55 s / 1,814,116 KiB, exit zero. Scratch snapshot about 221 MiB excluding temporary exports and existing caches. Individual subphase peaks were not instrumented. Phase 5 B was an offline generated tile change, cross-checked in both simulations, never routed. See [regimes](regimes.csv). Historical four H01 unavailable preloads remain FAIL with authorized exception, 108/112. No change to startup, PCB, oscillator, isolated reset, physical 49-tile, timing corner or translation status.
