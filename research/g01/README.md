# G01 · Does a shorter path improve a completed result?

**Keep early stopping for this monitor.** On the 7×7 native cyclic alarm, the two eight-port event designs completed the same 99 replies in 735 clocks, down from 879 on native S4. That saves **16.38% of elapsed time** and **15.35% to 15.52% of modeled on-chip energy** when each design finishes at its own last reply. It misses the 20% latency target. The 10% energy screen passes in that window. Under fixed arrivals the energy differences shrink to less than 0.4%. Early stop gets the same 144-clock reduction, still finishes 96 clocks sooner and uses fewer LUTs.

[TR-019 PDF](../../docs/pdf/TR-019.pdf) · [Editable source](../../docs/publications/TR-019.tex) · [Frozen plan](plan.md) · [25 gates](gates.md) · [Reproduction](../../hardware/g01/README.md) · [Evidence index](records.md)

## What the change buys

A vertex stores a thresholded source bit and an exposure bit. An active predecessor can propagate exposure. The required answer after every version is the full least reachable set and the interlock for every column. A cyclic deletion clears the entire derived map and reseeds all surviving roots. An epoch-qualified consumer must accept each result, even when its map did not change.

**Track E holds P03 fixed.** The original application enables east and south edges below the terminal rank, or just south in a cyclic session. Keeping that exact dependency graph leaves no active shortcut. H6, S8 and H8 have identical observations, commit schedules and service clocks to S4 within each architecture. Only E-S4 was routed. Extra disabled ports earned **zero equivalent-application cycle saving**. There is no timed energy comparison for the inactive extensions.

**Track N enables native arcs.** In cyclic mode, every graph is connected. A nonempty set of alarms exposes all 49 sites. This is a meaningful common observation, but a simpler global OR also solves it. In ranked mode, strict rank increase admits additional dependencies. H6 diagonals preserve rank so H6 and S4 have identical ranked graphs. The eight-port pair changes 13 of 792 ranked replies across four held-out histories. The differences occur in root311 (7), root313 (3), one313 (2) and root317 (1). An identical input at site 0 can expose site 48 only in the eight-port ranked case. Do not interpret a pooled native time as an acceleration of the original application.

![Logical ports, finite distances and ball growth](geometry.svg)

**H8 and S8 are the same graph under a port permutation.** H8 adds the axial distance-two pair (1,1) and (−1,−1) to H6. Its six axial rotations take 1, 2, 2, 1, 2 and 2 steps. Cardinal-only travel needs two moves for a diagonal. H6 combines opposite signs in one step and the eight-port designs combine either sign. The available diameter falls from 6 to 4 to 3. In the eight-port ranked graph the maximum finite shortest distance is 5 but the longest path is still 6. A distance bound alone cannot shorten an ordered scan.

[Graph definitions, cuts and open boundaries](geometry.md) · [Proof and protocol](refinement.md) · [Finite graph results](metrics.csv)

## Primary test on the large part

Every row below uses native cyclic loss, the signed raw frames from seeds 311, 313 and 317, a real threshold producer, and 33 consumed replies per history. Each starts with initialization and alternates 16 singleton insertions with 16 last-source deletions. The raw bytes vary. The thresholded sequence repeats exactly, so these are three switching traces of one semantic pattern. These are routed out-of-context designs on xc7a200tfbg484-1 at 11.765 ns. Time is projected from closed service clocks. Energy is Vivado's typical 25 °C routed functional activity estimate.

|Design|Arcs|LUT / FF|Clocks|µs|M replies/s|Dynamic nJ/reply|Total nJ/reply|
|---|---:|---:|---:|---:|---:|---:|---:|
|Event S4|196|571 / 559|879|10.341|9.57|0.837|13.529|
|Event H6|294|740 / 559|783|9.212|10.75|0.819|12.125|
|Event S8|392|861 / 561|735|8.647|11.45|0.840|11.453|
|Event H8|392|824 / 560|735|8.647|11.45|0.817|11.430|
|Early S4|196|540 / 559|783|9.212|10.75|0.825|12.131|
|Early H6|294|588 / 559|687|8.083|12.25|0.725|10.645|
|Early S8|392|612 / 559|639|7.518|13.17|0.711|9.938|
|Early H8|392|615 / 559|639|7.518|13.17|0.718|9.945|

There are 48 insertions. Each saves three service clocks on the eight-port graph. Each last-source deletion still costs five clocks and clears all sites. Both implementations perform 4,851 application write enables. Eight-port event evaluations actually **rise** from 5,664 to 5,856 on loss, while directed publication incidences double. Faster completion comes from shallower waves. More parallel work can increase activity even when fewer cohorts are needed.

The [first scored S8 insertion](waves.csv) makes this concrete. On service edges 3 through 6, respectively 1, 8, 16 and 24 sites change. All 49 are now true. Edge 7 evaluates another 40 pending sites without a change. The event engine checks empty on edge 8, snapshots on edge 9 and hands off on edge 10. Early stop uses its proved diameter cap to finish the last sweep on edge 6 and hands off on edge 8.

![Event and conventional evaluation, writes and directed incidence counts](activity.svg)

An observation on S8 event consumes 11.453 nJ versus 9.938 nJ on S8 early stop. Even H6 early stop is ahead of eight-port event in elapsed time, area and total energy. N-S4 and N-S8 early stop improve from 783 to 639 clocks, an 18.39% reduction, and save 18.08% modeled total energy. The geometric gain is shared. Early stopping's smaller starting time makes its relative improvement larger.

![Area, elapsed time, modeled energy and observed Pareto frontier](pareto.svg)

The nondominated points here are the conventional S4, H6 and S8 mappings. At fixed 49 sites, S8 event spends 50.8% more LUTs than S4 event and delivers 13.30 rather than 16.77 thousand replies/s per LUT. H8 spends 44.3% more and delivers 13.89. There is no area-normalized crossover. The two identical eight-port graphs differ by 37 event LUTs on this mapping. In the [equal-active-graph control](method.md#matched-controls-for-area-and-active-degree), N-S4 and N-H6 used the same 98 ranked arcs. H6 needed 169 additional LUTs and saved zero clocks. This experiment cannot isolate a unique cost per link or infer a physical tile geometry.

## What determines energy

The total power break-even factor for 879 to 735 clocks is 1.1959. S8 event dynamic power goes from 8.015 to 9.616 mW, just beyond that break-even point for dynamic energy alone. Dynamic energy rises 0.32%, while H8 dynamic energy falls 2.37%. With a modeled static contribution near 121.504 mW, saving 144 periods removes about 206 nJ of static exposure across 99 replies. That dominates the total result.

![Dynamic power separated into clock, logic and signals](power.svg)

The [paired screens](screens.csv) keep fixed-junction functional, SDF and 60 °C cases separate. Raising candidate dynamic energy by 5% and reducing reference dynamic by 5% leaves worst-case ratios of 0.8525 for S8 and 0.8507 for H8 against event S4. H6's nominal ratio of 0.8962 rises to 0.9023 and misses the robustness requirement. No calibrated uncertainty or general ordering of S8 and H8 follows.

![Own-duration modeled energy breakdown](energy.svg)

**A fixed horizon removes the advantage.** An additional 24 functional simulations offered those same loss histories every 20 clocks, including idle tails. All 99 replies completed in 1,980 clocks per build. Event S4, H6, S8 and H8 then cost 30.105, 30.145, 30.201 and 30.175 nJ per reply. The small changes are inconclusive. This test uses its own captured activity and cannot change the predeclared W1 result. On the original paced leaf case S8 event has a 0.21% modeled total advantage over early stop. It misses the 10% screen. The clock continues to run at idle. Idle has no valid-result denominator.

![Immediate and fixed-horizon service on identical cyclic histories](horizon.svg)

## Wider evidence

|7×7 held-out pool|Event / early clocks|Event / early nJ per reply|Event / early evaluations|Replies changed within track|
|---|---:|---:|---:|---:|
|E-S4|8,512 / 7,464|11.804 / 10.419|15,242 / 145,971|0|
|N-S4|8,304 / 7,290|11.560 / 10.231|28,459 / 137,445|0|
|N-H6|8,093 / 7,079|11.301 / 9.916|30,177 / 127,106|0|
|N-S8|7,946 / 6,931|11.124 / 9.730|33,068 / 119,854|13|
|N-H8|7,946 / 6,931|11.112 / 9.734|33,068 / 119,854|13|

Each pool has 1,089 observations. Against the same graph, early stop is faster on 30 histories and ties the three stable histories in each of the ten primary profile pairs. Small event energy wins occur on the three stable histories of N-S4 at side seven and N-H6 at side two. They do not carry over to a pooled win. The original stalled sink adds 2,158 clocks per large held-out pool. Changing time spent waiting can change an energy ratio.

![Terminal, dense and cyclic behavior by profile](regimes.svg)

There is no event cycle change on terminal singletons or alternating all-site ranked changes. On native cyclic deletions with survivors the final map is unchanged on all 67 such edits, yet clearing and reseeding cost 6,566 writes. The event median falls from 13 to 10 clocks with eight ports. This is global recovery. [Per-edit analysis](matrix.csv) distinguishes source density, reachable cone and actual changed values.

**Physical mapping.** All ten 2×2 and ten 7×7 primary builds met setup and hold at 20 ns on xc7a35tcpg236-1 and 11.765 ns on xc7a200tfbg484-1 respectively. On small quotients S4 has two unique neighbors and the others have three. The small results are alias tests. They do not demonstrate full degree. On both parts the critical setup endpoint is ready. The longest 7×7 state-to-pending event path delays are 5.376, 7.029, 6.647 and 6.726 ns for native S4, H6, S8 and H8. No pads or system clock insertion are qualified. [Implementation, activity and sensitivity](method.md)

![Closed targets, routed area and complete device service](timing.svg)

**CPU.** In the 7×7 comparison the closest event time across profiles and held-out histories is 17.825 times the resident hot CPU median, or 6.403 times the input-cold median, with method selected on development cases. This is a complete on-chip service projection against a measured native software kernel. The CPU has static reachability tables and computes the raw thresholds, delta, final map, column interlock, epoch and clearing status. External transfers, setup of fixed tables, transport orchestration and energy on the host are outside those figures. [Details](records.md)

**Larger arrays and hierarchy.** Side eight passed paired RTL replay and logical synthesis. Native event implementations use 1,077 to 1,473 Yosys LUT primitives and 711 FF. No timing or energy is inferred. At side 14 the mathematical diameters are 14, 9, 7 and 7. Nine gateways with 24 directed two-clock links on the seven-square S4 base reduce mean distance by only 3.98% and leave the diameter at six. This misses the prospectively required pilot condition. No gateway RTL was promoted.

## Decision

QG-CORRECT, QG-REFERENCE, QG-GEOMETRY and QG-TIME pass in the stated Boolean, sampled, bounded and out-of-context domains. QG-LATENCY fails. QG-ENERGY passes only on native loss against native event S4 at immediate completion. QG-COMPARE fails against matched early stop. The best evidence is a topology-native propagation improvement with a shared cyclic objective. There is no supported shortcut for the original P03 dependency graph.

**Stop this local geometry search.** A separately authorized study would be useful only with a real, fixed masked dependency network that cannot collapse to global OR. It would need to test a semantics-preserving transformation with every relay charged, against early stop and a direct precomputed-reachability solution, with at least 20% lower complete latency or 10% lower robust total energy than the stronger control. No follow-up or physical work is scheduled.
