# P03 independent gates

[Plan](plan.md) fffb690 · RTL 0552e57 · replay cd086fc · [commands](../../hardware/p03/README.md) · [source hashes](closure.sha256) · [delivery hashes](../../manifests/p03.sha256). File names below refer to this directory or the linked source guide. Each status concerns its stated digital scope.

|Gate|Status|Scope and evidence|
|---|---|---|
|G01|PASS|All anchor objects in order through 03d7f0a. research/p03 isolated. history.sh reproduces protected regular file digest and checks the symlink.|
|G02|PASS|P02 audit.py, history.sh, control.txt and control.csv. Checked original DCP seals, clock constraints and 16-version windows. No new P02 large placement claim.|
|G03|PASS|contract.md, signed byte generator and independent BFS in oracle.py. Ordered one-slot session.|
|G04|PASS|live.sv plus event2 and event7 routed profiles. Source comparison and column AND on actual data, no answer ROM.|
|G05|PASS|live_test.sv, race.sv, witness.csv and 33-step symbolic schedules. One accepted request maximum, no overlapping sink replacement.|
|G06|PASS|P02 stage audit, paths.csv by build, binary7 and performance.md. Only the admitted Boolean class bypasses two stages.|
|G07|PASS|mixed replay and masked step lemma. P01 unit controls rerun. Signed bit checks sampled and ordered clips retained.|
|G08|PASS|Global deletion recovery, alternate and last source cases, reset and 513-update wrap test. No asynchronous stale-message path.|
|G09|PASS|verification.md induction and empty frontier checks. Liveness conditional on legal sessions and eventual client take.|
|G10|PASS|axioms.txt, sat.txt, collision.txt and witness.csv. Three bounded two-row ring checks plus a P02 assertion probe. No universal translation or independently checked SAT certificate.|
|G11|PASS|verify.sh, original controls, mutations-first.txt and mutations.txt. All 15 selected P03 mutations detected after extending the reset test. Earlier escaped P02 mutant classified for its cohort.|
|G12|PASS|Two-side mixed replay 999 cases, live 1452 including init, old, event, fixed and early RTL.|
|G13|PASS|Seven-side matched replay 999 cases and same live sweep. 666 Boolean cases repeated through binary7. The historical 240 observation groups are projections of the 192 original versions, not independent extra events.|
|G14|PASS|event2/timing.rpt and sweep2/timing.rpt. Both 20 ns integrated digital designs meet setup and hold.|
|G15|PASS|event7, repeat7, sweep7 and early7 at 11.765 ns. All met both checks and guardband. Only the Boolean live chain is included.|
|G16|PASS|netlist.csv, net.sh and net_audit.py. Full P03 live event SDF fixture both sizes, functional gate replay. Historical P02 timeout remains. Exhaustive timing simulation open.|
|G17|PASS|F0 routing and timing audit performed. F0 original target failed, 20 ns alternate passed. Matched live sweeps closed and replayed, early7 also closed.|
|G18|PASS|analyze.py reconciles 1,452 frames for each live run, independent reachability and work counters. Stall records are observed. Additional arrival envelopes modeled.|
|G19|PASS|A08 ranked −47.53% and ring −49.18% busy time on timed binary7 versus P02. Same full observations. No improvement on signed.|
|G20|PASS|streams.csv, arrivals.csv.gz, timing.csv and crossover.svg. All seeds retained including unfavorable depth, dense and deletion streams.|
|G21|PASS|Preregistered O-SPARSE against fixed-length sweep only. Exact terminal singleton 197 vs 357 clocks on side seven, also faster with stalls for all held-out seeds. **FAIL against best matched control** with 165 clocks. No general sparse superiority.|
|G22|PASS|Side-eight simulation, native.cpp, measured batches and costs.csv. O-CPU **FAIL** separately. No timing or resource extrapolation to side eight.|
|G23|PASS|Fresh export cd086fc, verification script, independent CPU runs, 0552e57 large event rebuild, document and link checks. See guide for exact scope.|
|G24|PASS|Parent archive and existing regular files verified, H01 108/112 exception retained, local-only commits. No hardware interaction. Remaining risks in README.|

## Procedure and limits

The full P02 verification script ran in 122.27 s with peak reported RSS 1,818,096 KiB. A separately exported P03 control suite ran in 233.93 s with peak 1,820,488 KiB. Each vendor profile records its own usage. Largest implementation time 372.62 s, largest reported implementation peak 2,670,748 KiB. Sequential heavy jobs and 24 GiB process ceiling. CPU and lightweight RTL checks sometimes coexisted with Vivado. Tool timings are runtime receipts only. The first analysis assumed P01 XOR metadata counts on V1. The side-two overlapping frontier at historical index 8 showed 10 opportunities versus 8 XOR transitions. The corrected calculator uses union, matching the explicit RTL metadata predicate. Early exit on final-source loss needs one check even with no remaining seeds. A first predictor missed that check at record 299. Neither correction changed the answer oracle. An initial Lean script compared a partial axiom listing to the entire parent inventory and failed. The fresh replay compares complete outputs.

The original P02 G13 and G20 failures, P01 timing failures and historical missing preloads remain unchanged. No energy claim, actual device throughput, autonomous sensor, general constraint solver, external protocol or physical board qualification is implied. No new pass is initiated.
