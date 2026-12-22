# P01 · Local state propagation

**Selective execution works. Keep production investment deferred.** Seven-by-seven signed dataflow needed 99 busy clocks for 16 versions, down from 3,626. That comparison includes cold placement and rebuilds. The apparent CPU crossing vanishes once each response drains. At the requested period the interface needs 1,353 ns against 1,264 ns measured on the CPU, even with every request ready and every reply consumed immediately. Timing qualification is a separate requirement.

[Design freeze](contract.md) · [Offline example](../../hardware/p01/README.md) · [Qualification](gates.md) · [TR-015](../../docs/pdf/TR-015.pdf) · [Known failures](initial-failures.md)

![Clock budgets, state writes and event latency](chart.svg)

![Resource scatter and service sensitivity](tradeoffs.svg)

## What changed

There is no instruction issue, autonomous host scheduler or legacy protocol here. One event is an atomic parallel replacement of zero or more resident inputs. Embedded dependency metadata selects a fixed rule and individual sender gates. The host supplies the edits. It never computes changed descendants. Invalid Boolean words, prohibited gates, missing configuration, wrong mode or epoch and conflicting requests return error without applying any edit. Reset cancels work. A watchdog invalidates the configuration if a nonempty frontier survives its bound. Treat phases as valid only with a successful response. Epoch is the transaction number modulo 256, meaningful solely within this drained session. Replays a full wrap old cannot be detected. There are no cross-epoch internal queues.

```
idle → accept replacement → locally pending sites evaluate → empty check → reply → drain
                                 ↑                       │
                                 └── receiver pending ←──┘
ring removal → clear every derived register and seed from updated sources on acceptance
```

Electrical updates are simultaneous. A registered phase feeds the next tile, whose pending register captures a notification on the sender's commit edge. A tile evaluating at that same edge samples the previous value. A second notification wins over consuming the old obligation. Receivers cannot refuse internal delivery. No link has an independent delayed payload. Multiple events may not overlap. A stalled response holds the state and blocks acceptance. The only global operations are acceptance and validation, exceptional rebuild, reset, status and empty detection. Synchronous opportunities to evaluate occur every clock without waiting for a global next-round command. The combinational adder may toggle even for disabled tiles. Count architectural enables only.

## Refinement and failure boundaries

For every initialized history of admitted batches, retain the last accepted sources, gates and rule. Until successful completion an updated phase vector can be transient. At acceptance mark changed biases and children of changed gates. All other sites still satisfy their local equations on the current vector. At each edge, an unmarked site satisfies its equation, so selective evaluation gives the same vector as evaluating every site. If an equation becomes stale at the next edge, one of its enabled inputs changed and its sender marked the receiver. Hence empty pending during run is a sound completion test. No change is generated on that empty edge and ingress is closed. The next event starts only after reply acknowledgment. This proves work preservation by induction on edges and transactions under the registered-link assumptions.

* Ranked sites receive wrapped north and west. Each directed edge increments rank (row+column) mod n without crossing the mandatory cut at n−1. The bias-only first rank settles on the first opportunity and each higher rank one step later at worst. Signals outside the forward union of old and new affected cones do not change. Disabled directed arcs contribute zero. No folding of opposite directions on 2×2. The Boolean domain 0 and INT_MAX implements OR by saturation. Signed flow uses two separate 33-bit sign-extended sums with clipping after each. Unit weights preserve raw Q16.16 exactly. Reassociation fails on MAX, 1, −1.
* With only north enabled, a ring insertion starts at the previous least closure, a lower bound preserved by monotone growth. Deletion clears derived phase everywhere and seeds all remaining sources. After n steps every reachable site has a source witness of length below n. A last return notification can require one unchanged evaluation. All other sites stay zero. Keeping old phases on removal would permit a self-supporting true column. Deleting individual cyclic arcs is rejected. There is no general interval solver, convergence guarantee or additive-delta coalescing.
* The proof applies to an arbitrary finite history starting in a successful init. A response becomes available in at most n+3 inclusive clocks. Permanently withheld take blocks liveness. The sampled RTL is checked against both event steps and an independent BFS or ordered topological oracle. The [Lean module](../../formal/p01/Local.lean) proves the selective-step invariant and empty implication under explicit dependencies. A08 Dynamic.settle supplies the abstract rank bound. [Symbolic RTL](../../formal/p01/check.sv) checks 18 steps of a reset, ring init and two unconstrained four-source replacements with drain, including arbitrary deletions. Assertions check readiness, epoch, empty and exact column OR. Yosys SAT is trusted. No independent certificate, arbitrary-size machine proof or universal formal translation.

## Cost and decision

[Results](results.csv) include both seeds and cadences, [events](events.csv) include exact observations, [regimes](regimes.csv) split batches by size and global recovery. Held-out seed base 828, 16 versions each, all observed. CPU values are measured ns per stream. Service adds one clock per take. Both projections below use requested periods regardless of timing failures.

|Side / task|Legacy busy → A|A service clocks|Legacy receipts → phase writes|Metadata tile-edges|CPU ns|Service ns|
|---|---:|---:|---:|---:|---:|---:|
|2 reach|1095 → 53|69|184 → 24|73|68.20|1380|
|2 ring|564 → 54|70|96 → 42|64|65.21|1400|
|2 signed|1048 → 52|68|176 → 35|71|189.00|1360|
|7 reach|3871 → 85|101|7742 → 243|621|220.30|1188|
|7 ring|2016 → 92|108|4116 → 427|468|178.45|1271|
|7 signed|3626 → 99|115|7252 → 504|674|1264.19|1353|

Each initialization and clear charges n² phase writes even at zero. Metadata counts tile-edges writing bias/gate or changing pending, counting coincident writes once. Separate counters exclude controller flops and the edge resetting the test session. Combined proxy writes for the six rows are 97, 106, 106, 864, 895 and 1178. The small ring exceeds legacy receipts by this proxy. Legacy receipts are whole-tile updates with different payloads. No claim about total silicon switching. No-op evaluations equal evaluations minus writes excluding placement and rebuild clears. Message counts are enabled phase publications times fanout. Gate changes separately set pending, with no packet. Metadata and publication totals, every busy phase write and evaluation mask were cross-checked. Reading four times rather than sixteen saves consumption traffic only. The parallel response remains present every version.

CPU comparison repeats the [A08 harness](../dynamic/README.md) on logical core 12. [Raw timings](cpu/cost.csv) use identical native methods, 93 batches, three processes, steady clock, C++20 GCC 15.2 -O3 -march=native. Single thread, cache-hot stream throughput plus separate eviction stress. The removed bookkeeping experiment again saves 68.13% on 7 ring. The fastest tested CPU handles all events. The stress ablation is never a competitor. The event trial models a fully prepared synchronous peer. Packing, host validation, routing to the peer and physical I/O are unknown.

At period p with S additional stall cycles and host cost H the application lower scenario is (busy+16+S)p+H. For 7 signed the median budget is 107.45 clocks before H. At cadence four it falls to 99.82. Zero-drain arithmetic alone appears close, yet service needs 115. At 11.765 ns this corresponds to 11.83 million versions/s ideally for the measured sequence. A stalled consumer has no finite guaranteed rate. A burst must be buffered externally or held at its source. Each additional stall per version costs 188.24 ns per trace. Request fields alone are 34n²+12 bits excluding handshake and reset. Returning phases costs 32n² bits versus useful ceil(n²/8) Boolean bytes or 4n² signed bytes per observation. A hypothetical serialized adapter at 1 Gbit/s would spend at least 51.9 μs for sixteen 7×7 full request/phase exchanges before framing and waits. No such transport was implemented.

A simpler parallel stencil could iterate all sites for n steps then reply, with a fixed timer and no dirty reduction. With separate acceptance and empty-equivalent report that is 16(n+2) clocks, 64 or 144, before take. A column OR tree could instead serve rings directly and avoid deletion recovery. These analytic alternatives assume full parallel storage, wiring and arithmetic, with unknown routing. No FPGA superiority claim. Simulation-only variant B suppresses gate notifications when old phase is zero. A later change still publishes under the updated gate. It saves zero clocks in either original split, just 9 and 1 across the respective stress sets. Retain A.

Do not start P02 or board work. First require a real source and sink, a constrained registered boundary and end-to-end service below the best CPU budget with margin. A separately authorized falsification test could connect that peer and compare the same event schedule against a direct column reducer and fixed-step stencil. The current evidence justifies preserving the prototype for experimentation.
