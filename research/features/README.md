# A05 · Channel screening before parallel pair analysis

**Energy screening saved downstream work. CPU screening was the best implementation on sparse and mixed signals.** On 257 synthetic channels with 29 samples each, the screen reduced 22,366 nonzero-channel dot products to 528 on the sparse window. The same four-thread CPU executor took 6.73 μs with CPU screening versus 61.69 μs direct. On dense input it could discard nothing and cost extra. The TCFP implementation supplied correct features but added host packing, device work and transfers.

[Run offline](../../algorithms/spatial/features/README.md) · [TR-011](../../docs/pdf/TR-011.pdf) · [Design and rejected candidates](cards.md) · [Mapping and proof](contract.md) · [Gate ledger](gates.md) · [Raw case manifest](sweep.jsonl)

## Exactly what was transformed

For each aligned sensor channel return a clipped sum of squares. For each distinct pair report whether the absolute signed dot product reaches T×512². Return every channel score and the entire upper-triangular edge array with zeros elsewhere. A brief high-energy burst can qualify while signed inputs cancel elsewhere. This is a synthetic uncentered cross-product task with common units. It is neither normalized correlation nor a claim about a particular sensor deployment.

~~~text
Host X[D,T] ── whole-tile packing ──► TCFP square, copy, north accumulation
  │                                        │
  │                                Q terminal tuples
  │                                        ▼
  │                            Host merge scores and upper bounds
  │                                        │
  │                               Sort and assign pair ranges
  ▼                                        ▼
Immutable X ───────────────────────► Native CPU dot-product workers
                                           │
                         Unique result cells, join and return scores + edges
~~~

The application needs the original samples for surviving pairs. TCFP computes energy features. Host software checks saturation, merges blocks, sorts bounds and assigns tasks. This is **Class II data-conditioned preprocessing** over Class I host-supplied blocks. No device-generated partition or queue was found. Device replies were simulated for the fixture. The sweep used the checked model, with measured host routines and projected serial and fabric costs.

## Same output, three paths

B0 computes all required scores and avoids every pair containing a zero channel. B1 computes exact energies on the CPU and screens before the same dot kernel. B2 uses terminal summaries and conservative upper bounds. All three materialize identical score and adjacency arrays. No approximate path. B1 and B2 happened to schedule the same pairs in the sweep. A targeted saturation witness demonstrates that B2 can schedule extra work.

|257 × 29 window|B0 pairs|B1 / B2 pairs|Edges|B0 μs|B1 μs|B2 host only μs|B2 projected ms|
|---|---:|---:|---:|---:|---:|---:|---:|
|Sparse|22,366|528|528|61.69|6.73|38.41|2,307.58|
|Mixed|26,565|8,256|8,256|71.81|27.00|64.01|2,307.61|
|Dense|32,896|32,896|32,782|85.77|91.34|120.87|2,307.67|

These are four-thread batch medians from the seven-side comparison. B2 host time includes serialization, simulated reply parsing, scheduling and execution. B2 projection adds serial and device time. The [fresh run](repeat.csv) gave sparse medians 60.05, 6.75 and 39.08 μs respectively. These repeated hot windows are throughput samples. Timing variability and the small synthetic population preclude a general speedup claim.

![Matched pair counts, measured software, scale and sensitivity](comparison.svg)

## New schedule finding

The first implementation used the A01 terminal cut. A wrong-mask control changed interior prefixes while leaving the requested terminal value correct. At exactly n−1 steps, no wrapped value can reach the last row of an initialized column. The proof uses the terminal dependency cone. It permits **removing all mask instructions** when returning only that row. Both schedules are preserved.

|Profile|Masked commands → terminal|Issue span → terminal|Outer clocks → terminal|Cold upload saving|
|---|---:|---:|---:|---:|
|7×7 A200T-P1|14 → 8|339 → 189|343 → 193|24 bytes|
|2×2 H05-C|4 → 3|91 → 67|95 → 71|4 bytes|

Each site still commits on each command. The shorter seven-side sequence saves 150 outer clocks per block. Its unmasked interior rows must not be substituted for A02 prefix repair state. On the large window the native busy projection fell from 746.55 to 420.07 μs on seven. The number of query and load exchanges did not change.

## Capacity, traffic and break-even

The large window is 14,906 input bytes. The energy output is 1,028 bytes, a **14.5-fold reduction for the energy statistic alone**. The edge task also retains the input. Upper bounds cost 2,056 bytes, sorted IDs and range ends another 2,056, and the adjacency output 66,049. The 67,077-byte application output stays on the host. Internal allocations are described in the [contract](contract.md).

|Large window|2×2|7×7|
|---|---:|---:|
|Resident observations per block|4|49|
|Blocks / padding slots|1,935 / 287|185 / 1,612|
|Requests / replies, bytes|164,512 / 73,292|158,237 / 21,672|
|Returned state payload, bytes|61,680|20,560|
|Total encoded bytes / exchanges|237,804 / 5,807|179,909 / 557|
|Input bytes divided by encoded bytes|0.063|0.083|
|Commands / tile receipts|5,805 / 23,220|1,480 / 72,520|
|Aggregate busy clocks|137,385|35,705|
|Sparse projection, free link|2.807 ms|0.458 ms|
|Sparse nominal projection|20.646 s|2.308 s|

**No projected system advantage.** On seven, B2 host preparation alone took 33.40 μs versus 1.91 μs for conventional energy computation. Planning and downstream work took about 1.70 and 3.13 μs. With transport and host preparation both made free, the projected busy interval alone exceeds the entire measured CPU-screened pipeline by more than 60 times. Increasing downstream cost affects both screened paths equally when they select the same pairs. A faster link alone cannot close this gap.

Windows of 15×13, 65×29 and 257×29 give nominal sparse projections of 73.21, 619.50 and 2307.58 ms on seven. With 1 ms extra wait per exchange the largest becomes 2864.58 ms. Half bandwidth and 5 ms waits give 7399.71 ms. Independent windows reload all blocks. Compatible program retention could avoid only the initial B/P pair (74 bytes on seven, 54 on two). No live reuse or update-rate advantage is assumed.

On the sparse large case the four-thread screen avoids 97.64% of direct dot tests. A simple amortized estimate divides B1's extra planning cost of about 1.53 μs by 21,838 avoided pairs, about 0.07 ns of aggregate elapsed time per skipped pair to break even on that cost alone. Actual cache and thread overhead are included in whole timings. The hot B1 path is slower with four threads than one on the two smaller sparse windows. On 257 sparse channels the four-thread B1 speed ratio is 1.42 versus one thread. The busiest static worker gets 144 of 528 dots, 1.09 times the mean. Skipping pairs saves logical input reads, but locality, output clearing and the join limit speedup. Dense screening adds roughly 5.57 μs to B0 without eliminating a dot.

[All timing distributions](host.csv) · [Derived metrics](cost.csv) · [Initial masked comparison](masked/cost.csv)

## Engineering decision

1. **Use the CPU screen for suitably sparse windows.** Consider a dense bypass if occupancy can be identified cheaply. Measure on real application distributions before adopting a policy. No automatic selector has been qualified.
2. **A06 first.** Test resident data reuse across multiple observables sharing an already resident source, or produce a tighter signed summary with a proof that the downstream task no longer needs raw X. Include the cost of obtaining the initial resident state. Retain a direct CPU and a screened CPU comparator.
3. **P01 conditional.** A terminal phase-only reply would remove 15,420 state bytes on seven, but still leave load and fabric costs. Specify versioned lane selection, atomic completion and bounds checking before considering it. A packed input path would need signed extension, fixed scale, explicit padding and exact state initialization. Parser buffers, timing and proof risks are unmeasured. Neither change by itself is justified by a CPU crossover here.
4. **H06 pending separate approval.** Use the exact H05-C image and verified board identity only after resolving startup and reset prerequisites. Measure the fixture first with independently timed requests, status, readback, clock calibration and per-session raw captures. Preserve abort conditions. No board work in A05.
