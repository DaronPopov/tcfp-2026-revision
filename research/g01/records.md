# Reading the evidence

[Decision](README.md) · [Provenance](provenance.md) · [Gate ledger](gates.md) · [Reproduction commands](../../hardware/g01/README.md) · [Versions](versions.txt)

## Join keys

A profile key such as NH87 means track N, H8, side seven. Prefix with event or early for a build. Append net or timed for its routed functional or delay trace. The graph hash is the SHA-256 of the canonical descriptor, including its final line feed. The profile manifest binds the graph to the wrapper, tile source, packed constants and bench. A build manifest in the route directory binds the synthesizable inputs and Tcl script. The row identifies the algorithm, part by size, period and resulting constraint and checkpoint hashes. The algorithm selects FIX at elaboration.

To follow one result, start with eventNS87, job loss in [efficiency.csv](efficiency.csv). This uses NS87, event, loss, seeds 311/313/317 in [costs.csv](costs.csv). In [work.tar.gz](work.tar.gz) inspect profiles/NS87/event/frames.csv and live7. Each matching W1 label in [windows.csv](windows.csv) is eventNS87net with loss311_run, loss313_run or loss317_run. Find the corresponding index.csv in main/eventNS87net inside [traces.tar.gz](traces.tar.gz) and the original power/eventNS87net files inside [power.tar.gz](power.tar.gz). Use eventNS87timed for the delay check. The same input and output hashes must match on all four native cyclic shapes and both engines. The service counter is schedule-specific.

## Source, digital and model records

|File|Reader's guide|
|---|---|
|[Catalog](catalog.csv) · [64 descriptors](descriptors.tar.gz) · [Gateways](hierarchy.json)|Four sides, two boundaries, four shapes and two tracks. Every tuple contains available arcs and both static masks. The gateway descriptor is separate.|
|[Metrics](metrics.csv) · [Orientations](orientations.csv)|Finite distance histograms, balls, SCC, cuts, load, span and six axial rotations. See [definitions](geometry.md).|
|[Profile sources](profiles.tar.gz) · [Wiring](wiring.csv)|All 21 actual RTL profile pairs. One source closure per shape/side/track with compile-time algorithm choice. Source bits are constant index fields, not RAM.|
|[Work](work.tar.gz)|42 complete legal-stream RTL transcripts and graph-specific stimulus files. Each live file gives session, version, hexadecimal packed raw frame, map, cohort count, clear and source delta followed by one pending, move and publication mask triple per active cohort.|
|[Qualification](qualification.tar.gz)|History checks, old control replay, all proof logs and witnesses for the final statements in bounds/formal, cocotb logs, scan fixtures, CPU samples, lint and synthesis logs. Also preserves earlier failed attempts and superseded hypotheses.|
|[Axioms](axioms.txt) · [Registry](../../formal/registry/g01.md) · [Mutations](mutations.csv) · [Directed scans](scans.csv)|Lean kernel dependencies, separate bounded SAT checks, caught and missed mutants, and verification-only RTL for chains, segmented scans and diamonds.|
|[Pooled counters](pools.csv) · [Histories](costs.csv) · [Edit matrix](matrix.csv)|Service in clocks, writes and metadata in enabled sites, edges in labelled arc incidences. Site fractions divide summed counts by frames times site count. Affected cone starts from edited sites. Depth counts source evaluation as one, and zero for no edits. Active fraction uses total directed ports.|
|[Scored wavefronts](waves.csv)|The first loss311 insertion of a single source at site zero. Each expected commit mask was checked in RTL. Stage 1 commits on edge 3, counting input admission as edge 1. Compare the cumulative column against the independent graph ball.|
|[Arrival analysis](arrivals.csv.gz)|Intervals 1, 6, 12 and 20 in clocks. The next offer follows the last accepted edge by the indicated interval. A held offer waits for readiness. End includes the last take. Worst counts from offer through take. These are service-trace calculations. W2 power uses its own clocked testbench.|
|[Logical synthesis](scale.csv)|Yosys flattened LUT primitives and FF counts, no timing estimate. Only E extensions and side eight are screened here. Verilator lint includes all pairings.|

### Cases and units

Each static configuration uses 44 histories of 33 frames. Seed 303 is the development set. Only seeds 311, 313 and 317 contribute to the 33 held-out histories. The 42 transcripts each contain the same count of accepted observations. They are repeated comparisons on shared inputs. The pinned mixed signed-shell stream of 999 per primary size stays separate. See the [original case generator](../../hardware/p03/oracle.py) and [sealed input hashes](../p03/inputs.sha256).

|Mask|Class|Generator after initialization|
|---|---|---|
|Ranked|stable|No threshold changes. Raw inactive bytes can change.|
|Ranked|one, two, row|Toggle a uniform subset of size 1, 2 or n. The historical name row denotes a count, not row locality.|
|Ranked|all, cluster|Toggle every site, or n consecutive row-major IDs with wrapping from a uniform start.|
|Ranked|leaf, root|Toggle one uniform terminal or rank-zero source.|
|Cyclic|alternate|Alternate between roots 0 and n together, and root n alone.|
|Cyclic|loss|Alternate site 0 alone and no sources.|
|Cyclic|ring|Toggle one uniform site. The historical case name does not restrict Track N to a ring.|

Inactive bytes come from −128, −1, 0, 9 and active bytes from 10, 11, 127. Init ignores the raw sample and still earns one required observation. No invalid result is counted. The separate pin suite includes identical raw repeats and every possible singleton, including both orientations of the added links. A held request spans 50 blocked edges. There are 1,062 directed edits per two-square run and 216 per seven-square run, across both session types. Durations in the bench for verification fixtures carry no frequency claim.

The nominal full application bitmap and interlocks are 6 or 56 bits before status. The live response including epoch, elapsed clocks and status packs into 4 or 10 bytes. A large history would require 33 × 49 sample bytes and 33 × 10 response bytes if externally serialized at byte granularity, plus request controls and framing. These are payload counts only. The comparisons assume resident endpoints and do not assign a transport cost.

### How local were the edits?

The case name describes how inputs were drawn. For a spatial check, take NS47/event/frames.csv from [work.tar.gz](work.tar.gz), omit seed 303 and set the previous source bitmap to zero at each initialization. On subsequent rows, take the XOR with the preceding source bitmap. Restrict the available periodic S4 edges to these edited vertices. Count connected components by flood fill. A multiple-cluster edit here requires at least two components with at least two sites each. Sum k, cone, changed, service and eval over the same frame indices. Read early service from the matched NS47/early rows. The cone follows the active directed mask and includes edited sources. These descriptive totals exclude initialization, stall and idle clocks. There are 96 edits per row.

|Case|One component|Multiple clusters|Edited sites|Cone sites|Map changes|Event evaluations|Event / early clocks|
|---|---:|---:|---:|---:|---:|---:|---:|
|leaf|96|0|96|96|96|96|576 / 480|
|root|96|0|96|2,688|622|1,139|882 / 786|
|two|7|0|192|1,771|186|535|679 / 583|
|row|0|38|672|3,344|360|1,508|744 / 648|
|cluster|18|47|672|2,789|290|1,367|744 / 648|
|all|96|0|4,704|4,704|4,704|9,072|912 / 816|
|alternate|96|0|99|4,704|147|6,069|933 / 786|
|loss|96|0|96|4,704|4,704|5,664|864 / 768|

The component columns do not sum to 96 when a disconnected edit has fewer than two nonsingleton components. For example, the two-site case has 89 pairs of isolated sites. The historical cluster generator can straddle a row boundary. Its first held-out edit (index 529) has component sizes five and two. The first multiple-cluster row edit (index 466) has sizes four, two and one. Root and leaf each edit one source, yet the root touches 28 times as many potential dependents. Alternating roots and last-source loss each have a full-size cone on every edit, while the number of changed outputs differs by a factor of 32. This distinction matters when comparing sparse updates with global invalidation.

## Native CPU

[Source](../../hardware/g01/native.cpp) · [Inputs](../../hardware/g01/cpu.py) · [Driver](../../hardware/g01/cpu.sh) · [Per-case timings](cpu.csv) · [Ratios](native.csv)

The platform is a Linux i7-11700, logical CPU 12, GCC 15.2 at -O3 -march=native, C++20. Signed AVX2 comparisons threshold the same bytes. Each update uses XOR for producer changes. An unchanged source bitmap reuses the previous map. For ranked runs method 0 walks set bits and ORs their static reachability bitsets. Method 1 combines 256-entry tables for each 8-bit chunk. The allocated static tables have 64 + 8 × 256 words, 16,896 bytes in total. Cyclic E uses column OR and cyclic N global OR, both with change detection. The oracle supplies the static relation and expected observations independently of the measured kernel. No expected output is passed to the solver. Every measured call writes all replies including source delta, epoch and clearing flag, and an opaque memory barrier consumes the output. Runs check all outputs against the oracle.

Input and result storage, static table construction, file handling and validation are outside the timed region. The legal session is known. Scheduling debug outputs and stalls have no CPU analogue. CLOCK_MONOTONIC_RAW reports 1 ns resolution. Each of three executions discards six warmups, then takes 31 samples per method and residency. Hot uses 512 invocations per batch. Input-cold flushes only the input cache lines and fences before timing one invocation. It is neither a cold process nor a flush of code and lookup tables. No timer overhead is subtracted. The per-history summaries use minimum, median, nearest-rank p95 and maximum across the 93 samples. Host load, cache and frequency variability remain. These numbers are empirical, and repeats need not be byte-identical.

For each profile and residency, select the method with the smaller sum of 11 development medians. The primary ratios divide complete projected device ns by the corresponding selected CPU median in ns. The alternative best columns select the smaller measured median per case and are secondary. Method 1 wins the development sum for all routed profiles. For NS87 loss311 the hot median and p95 are 58.359 and 64.047 ns per whole history, input-cold 208 and 523 ns, event 2,882.425 ns, early 2,505.945 ns. All include initialization. No CPU-energy comparison follows.

## Physical and power records

|File|Meaning|
|---|---|
|[Routes](routes.csv) · [Physical archive](routes.tar.gz)|Twenty original implementations, functional netlists, constraints, Tcl closure hashes, min/max reports, congestion, DRC, point-to-point timing exports and raw utilization. No bitstreams.|
|[Paths](paths.csv) · [Placement](placement.csv.gz) · [Fabric](fabric.csv) · [Endpoint delays](link_delay.csv)|Pin-level paths with delay decomposition, placed state coordinates, unique PIPs and nodes, coverage by direction. See [measurement scope](method.md).|
|[Trace archive](traces.tar.gz) · [Pin checks](pins.csv) · [Bus counts](bus.csv)|The generated P04 drivers, stimulus, jobs, log and index per implementation and simulation kind. Trace hashes and per-window activity evidence.|
|[Coverage](coverage.csv) · [Annotation](annotation.csv) · [Power reports](power.tar.gz)|Independent switching comparisons, raw high-impedance and unmatched counts, text reports, XML and import logs.|
|[Windows](windows.csv) · [Categories](parts.csv) · [Pairs](pairs.csv)|Power in mW, duration in ns and energy in nJ. The per columns divide by correct replies. Engine pairs use the same graph. Geometry pairs use the appropriate S4 control. Job groups overlap. Never sum subgroups and pooled rows together.|
|[Efficiency](efficiency.csv) · [Screens](screens.csv)|Routed service, energy, resource normalization and Pareto flags. Dominance requires no worse LUT, FF, time or energy and at least one strict gain within a comparable semantic class. Ratios are candidate divided by reference.|
|[Idle subtraction](horizon.csv) · [Paced study](pace.csv) · [Paced reports](pace.tar.gz)|Idle subtraction is a secondary estimate. The separate fixed-clock comparison is a captured trace, never a scaled W1 average.|
|[Fresh run](fresh.tar.gz) · [Repeat comparison](repeat.csv) · [Rebuild audit](reproduction.md)|Independent native implementation, activity, route and timing replay with scope of determinism.|
|[Digital export](digital.tar.gz) · [Document digests](document.sha256)|Final source, replay, proof, scan and mutation receipts. The PDF, layout text and nine rendered pages have separate digests.|
|[External hashes](external.sha256) · [P04 inventory](protected.sha256.gz) · [G01 manifest](../../manifests/g01.sha256)|Large scratch objects remain at the documented path. The protected list applies to the parent export. The new manifest excludes itself.|
