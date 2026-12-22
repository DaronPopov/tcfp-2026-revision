# A04 · When the next computation consumes the grid

**Two complete applications run without a host decision between stages.** A double integrator passes a velocity history through the bias lane. A two-hop detail filter consumes a second neighbor sample directly in subtraction. Both work on the frozen 7×7 and 2×2 controllers. On warm inputs each needs one Z exchange instead of four staged exchanges for the same complete final observation.

**Use the CPU for these standalone problems.** Even the nominal program-busy interval alone exceeds the faster measured CPU median in all four comparisons. Transport dominates the full projection. The useful architectural result is that the chip can hand off data between different transformations while retaining a fixed configuration.

[TR-010](../../docs/pdf/TR-010.pdf) · [Run an example](../../algorithms/spatial/resident/README.md) · [Cards and contracts](cards.md) · [Capabilities and proofs](machine.md) · [Qualification](gates.md) · [Paired costs](cost.csv)

## What one job produces

Each job consumes a fresh signed grid. Row zero has zero prior velocity and position. Integration first accumulates acceleration down each column, then accumulates those velocities into positions. Saturation occurs after each add. An impulse of one raw unit at row zero produces 1,2,…,7 in its column. The second pass uses every velocity. A clipped prefix cannot generally be replaced with an ordinary triangular sum.

Detail estimates a periodic field's background from all two-hop walks. Each of four ports contributes its neighbor divided by four with signed floor. The application returns the clipped difference between the original and the twice-filtered field. Two hops include diagonal paths. The two-site axes duplicate opposite ports. A constant raw −1 input gives residual 3. This is a useful warning for anyone expecting exact cancellation of a constant background.

## Matched cost

Cold bytes include configuration and program upload. Warm bytes include a fresh complete input and final response, with the same resident configuration and words. Each entry below uses the same final-only output. The staged and batch routes use four stored words for integration and two for detail. The flat Z route stores the expanded instruction list.

|Profile / application|Cold bytes staged / batch / flat|Warm bytes staged / batch / flat|Flat words|Issue span / outer clocks|Cold projected ms staged / batch / flat|
|---|---|---|---:|---|---|
|A200T-P1 integration|1769 / 1763 / 1770|1711 / 1705 / 1632|24|584 / 588|22.731 / 22.654 / 22.742|
|A200T-P1 detail|1752 / 1746 / 1682|1702 / 1696 / 1632|2|44 / 48|22.506 / 22.425 / 21.604|
|H05-C integration|230 / 224 / 205|172 / 166 / 147|4|91 / 95|19.986 / 19.465 / 17.815|
|H05-C detail|222 / 216 / 197|172 / 166 / 147|2|43 / 47|19.290 / 18.769 / 17.118|

Staged, batch and flat use 6/5/3 cold and 4/3/1 warm exchanges. Switching the seven-row integrator from four stored words to 24 costs 80 extra bytes once. For K jobs flat saves 79K−80 bytes against staged and 73K−80 against batch. Both cross at K=2. One cold flat job trails staged by about 11 μs at base rates. A guard exceeding roughly 3.7 μs per exchange repays the three saved waits at the measured median host cost. Against batch the corresponding threshold is about 44 μs. These are scenario thresholds, sensitive to timing variation.

![Seven-row resident programs and transfer costs](cost7.svg)

![Two-row resident programs and transfer costs](cost2.svg)

## Native and useful work

For m=n² sites the application output is m signed words, 196 or 16 bytes. Q or Z returns 16m state bytes. Flat Z costs 11+17m request and 4+16m reply, or 33m+15 total, the floor for this full-address Z route. Separate L and Q each cost 3+17m. Each Y costs 6+9d for d descriptors. B and P add 42+4w bytes for w stored words. This is an accounting bound for the tested load and observation contract. No global minimum over every possible compression or protocol path is claimed.

One warm output site costs 33.31 or 36.75 bytes on seven or two. Integration requires 2n(n−1) non-source serial prefix additions. Its spatial depth is 2(n−1) pairs, with 4(n−1)m receipts. On seven this means 84 useful serial additions, 24 commands and 1,176 receipts. The A04 route carries 0.0515 useful additions per warm byte. Detail uses two neighborhood outputs and one subtraction per site, giving 147 logical updates, 98 receipts and 0.0901 updates per warm byte on seven. These unlike logical units are workload-specific. The [ledger](cost.csv) also counts actual phase changes independently of receipts and writes into bias. No padding or repeat beyond the defined horizon contributes to the result.

Issue span is first issue through last retirement per launch, summed across host gaps. Outer clocks measure the first rise to last fall of program busy, excluding between-request waits but including internal descriptor transitions. The added passive monitor samples edges in the frozen byte bench. The seven-row integration staged issue windows are 291 and 290 clocks, with 589 outer clocks total. A single batched Y spans 586 with 590 outer clocks. Flat Z spans 584 with 588 outer clocks. Batching reduces traffic and can add controller time.

## Application versus laboratory cost

|Job|CPU simple / optimized ns|Python flat cold / warm μs|Python audit μs|Nominal flat busy μs|Warm base ms|
|---|---|---|---:|---:|---:|
|7 integration|54.5 / 71.7|36.95 / 38.08|1793.1|6.918|20.974|
|7 detail|288.0 / 173.7|33.62 / 36.34|264.8|0.565|20.965|
|2 integration|2.3 / 2.6|18.28 / 16.78|56.7|1.900|12.779|
|2 detail|8.7 / 3.2|16.23 / 15.11|45.8|0.940|12.776|

[Raw trials](timing.jsonl) and [fresh rerun](repeat.jsonl) use one logical CPU (3), i7-11700, Linux, Python 3.14.4 and g++ 15.2.0 C++20 -O3 -march=native. Native steady_clock measures 60,000 jobs per batch, cycling the same three decoded inputs with hot data, no file I/O. The application writes phase results and also seam values when requested. A compiler memory barrier keeps outputs live. Input copies into hardware tuples count on the accelerator path. CPU inputs already reside in contiguous signed arrays. No CPU is asked to export simulator scratch or return remote protocol evidence. The two-pass column routine actually beat the row-wise fused integration routine. The faster filter shares tap floors and exploits the two-row alias identity. No ideal linear shortcut was substituted for clipped arithmetic.

Python perf_counter_ns measures a complete offline planner, packing, prebuffered reply parsing, retained-field checks and output projection, with a new lease on cold trials. Warm trials still rebuild the host packet templates. Cold uses the first fixture, warm cycles through all three. Both use two warmup batches and eleven measured batches of 40 cold or 120 warm jobs. Native follows the same warmup and batch count. JSON ns values are batch totals divided by calls to obtain per-job times. Reported values use medians. The [CSV](cost.csv) includes extrema. Audit measures separate Python model, full trace, reply construction and independent specification, excluding HDL and C++ simulation. No timing sample is a golden output. The rerun gave 53.6 and 172.4 ns for the faster seven-row CPU paths. Scheduling, cache state, clock scaling and timer overhead affect these small samples.

## Projection and decision

In seconds use host time + busy clocks × period + 10 × total bytes / baud + exchange count × extra wait. Disjoint serialization assumes no overlap, no retries and an already established exclusive session. Replies and tail bytes count once. Unmeasured driver, USB, parser, launch and drain delays outside busy are represented only by extra wait. No physical calibration. H05-C uses nominal 20 ns and 115200 8N1. P1 is a digital scenario using its 11.765 ns constraint and 109 clocks per bit. The CSV includes free transport, nominal, 1 ms added per exchange and half bandwidth with 5 ms waits. For cold seven-row integration with 1 ms guards, staged/batch/flat give 28.731/27.654/25.742 ms. Even at free transport the Python plus busy cost for flat is 43.9 μs versus about 55 ns for the CPU. No positive wait or slower link can close that gap. No physical or energy advantage follows.

|Follow-on|Observed limit|Narrow experiment and decision|
|---|---|---|
|A05 first|Both applications need every output. Complete tuples carry 12 extra bytes per site.|Find a consumer requiring a genuinely small answer. Test addressed Q after L/Y versus Z. For j results the warm cost with one descriptor is 21+17(m+j) bytes. Under this schedule it beats 33m+15 when 17j < 16m−6. Count sparse-observation assurance separately.|
|P01 conditional|The full integration handoff loses acceleration. Orthogonal scans need different taps and cuts. Memory use peaks at 24/512 words.|Defer memory expansion. Consider a lane-selected result format only if full state becomes unnecessary. Saving at most 12m reply bytes needs lane and generation semantics, new parser verification and stale-data handling. It cannot overcome the measured CPU gap by itself.|
|H06 later|H05-C still has bounded startup evidence only.|After separate authorization bind the exact image and board to the [H05-C profile](../../hardware/profiles/H05-C.json), verify identity, corrected startup, reset scope and independent timing calibration. Preserve raw replies and packet timestamps across independent sessions. Repeat A01 controls, A02 edits, A03 matched routes and A04 staged versus resident cold/warm trials. Compare CPU outputs and isolate host, wire and fabric intervals. Stop on ambiguous completion. No hardware work in A04.|
