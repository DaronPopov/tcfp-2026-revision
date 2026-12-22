# A03 · Where the repair time goes

**Keep the program resident, validate each observation once and use the existing Z command.** For the 26-version digital 7×7 prefix this removed 26 of 78 exchanges and 281 of 25,741 bytes relative to A02 seed. All 1,274 four-word tuples were freshly returned. Host median fell from 5.113 to 1.045 ms. Execution remained 5,004 clocks. Serialization still dominates at the assumed baud. For a standalone prefix the CPU suffix routine is the better choice.

[TR-009](../../docs/pdf/TR-009.pdf) · [Run offline](../../algorithms/spatial/reuse/movement/README.md) · [Contract](contract.md) · [Audit](gates.md) · [Trial plan](design.md) · [Per-version ledger](ledger.jsonl)

## Matched observations

Full uses the A01 direct horizon with A02 sparse resident edits. Plain propagates. Seed adds the first update on the host. Fast changes validation and planning only. Wire changes framing only. Both combines fast and wire. Priced may choose plain for expensive seed sets. Every path includes initial setup, a full reload after deliberately stale metadata, all required replies and final drain. No retries. Arrows are from the host perspective. Timings are ms per complete stream. Brackets span the minimum and maximum batch means.

|Side and route|Host median [range]|Request → / ← reply|Exchanges|Clocks|Receipts|Projected ms|
|---|---|---|---:|---:|---:|---:|
|7 full|4.924 [4.575–8.572]|5243 / 20543|81|8814|17836|335.70|
|7 plain|5.035 [4.842–6.574]|5232 / 20539|80|6123|12446|335.59|
|7 seed|5.113 [4.512–5.603]|5210 / 20531|78|5004|10192|335.27|
|7 fast|0.876 [0.786–0.925]|5210 / 20531|78|5004|10192|331.03|
|7 wire|4.845 [4.612–5.396]|4955 / 20505|52|5004|10192|331.40|
|7 both|1.045 [0.990–1.183]|4955 / 20505|52|5004|10192|327.60|
|7 priced|0.944 [0.915–1.030]|4955 / 20505|52|5249|10682|327.50|
|2 full|0.615 [0.587–0.638]|927 / 1193|54|1547|272|184.67|
|2 plain|0.594 [0.586–0.655]|916 / 1189|53|1080|192|183.34|
|2 seed|0.649 [0.641–0.665]|828 / 1157|45|446|80|172.97|
|2 fast|0.242 [0.216–0.252]|828 / 1157|45|446|80|172.56|
|2 wire|1.093 [0.714–1.135]|785 / 1146|34|446|80|168.72|
|2 both|0.217 [0.203–0.337]|785 / 1146|34|446|80|167.85|
|2 priced|0.204 [0.201–0.221]|785 / 1146|34|493|88|167.84|

The 17-version 2×2 stream returns 68 tuples. Its inputs differ from 7×7. At each size both has exactly the seed retirement histories, including intermediate hashes and commit masks. A receipt counts a whole tile even on an equal write. Full pays for one null launch. Skipping it saves 339/91 clocks and 15 bytes on 7/2. Warm seeded no-ops still read the entire grid.

![Seven by seven paired cost charts](cost7.svg)

![Two by two paired cost charts](cost2.svg)

## What the CPU does

[Original A02 planner timing](baseline.jsonl) reproduced seeded medians of 4.399 and 0.490 ms on decoded arguments. The table includes a common application wrapper around the unchanged plans. It parses big-endian signed input arrays, constructs the session, finds changes, checks legality, serializes, obtains prebuffered responses, decodes status and all data, validates, retains an immutable grid and materializes phases. Host timings exclude simulator, file access, actual driver and UART, with preloaded reply references returned by a callback. Application inputs use 196/16 bytes per version and phase output uses the same payload. The richer observation is 784/64 bytes per version.

The wrapper checks each result immediately. A02's planner additionally revalidates the previous shadow. Fast reuses the previous check under exclusive ownership. [Isolated warm components](parts.jsonl) on seven cost 58.08 μs for A02 validate, 31.66 for graph and 39.10 for depths including another graph. The scalar planner including serialization before route selection takes 5.38 μs. Checking all local equations takes 7.20 μs. These overlap conceptually and cannot be summed with the table. Prefix certification takes 46.14 μs once versus 7.88 on two. The specialized checker still performs a clipped add per site. It effectively checks as much arithmetic as a CPU prefix.

[Host records](host.jsonl) store stream means in ns and separately instrumented stages per batch. Each stage array starts with construction, then pairs of parse-through-route and receive-through-return times per version. Seven-side seed stage medians total about 63, 4417 and 517 μs respectively versus 60, 496 and 491 for both. Stage samples include timer overhead. Peak traced Python allocations excluding prebuilt fixtures were 29,006/22,433 bytes for seed/both on seven and 3,280/2,916 on two. A separate fresh A01 model plus topological audit cost 28.894/0.786 ms, excluding C++ and RTL. The ordinary incremental CPU prefix with the same inputs and phase output took 0.093/0.012 ms. It has no remote-state assurance obligation. It wins even before serial transfer.

Python 3.14.4 on an i7-11700, Linux affinity CPU 3, one thread, perf_counter_ns, two warmups, 11 batches of 20 full streams (one stream for costly audit). Separate traced peak run. The original A02 microbenchmark uses its own one warmup and nine batches of 30. Normal OS scheduling and frequency scaling remain variable. Fixed method order, batch spread and single-machine sampling preclude ranking small timing differences confidently.

## Model and crossover

Add host seconds, (request + reply) × 10 / baud, fabric span × period and exchanges × extra wait. The serial model waits after each command with no overlap. Extra wait covers only uncounted time. Byte injection, status handling inside the controller, USB buffers, inter-byte gaps and startup are not independently timed. No telemetry or startup is removed from a live session. The analysis starts at verified idle. H05-C uses nominal 20 ns and 115200 8N1 from the [historical runner](../../TCFP-H05-resume/C/physical/tworeset.py) and 434 clocks per bit. P1 is hypothetical at its 11.765 ns constraint and 109 clocks per bit, about 780 kbaud. [H02](../../TCFP-H02/docs/H02_REPORT.md) used a different six-exchange workload and telemetry. Its roughly 96 ms is unsuitable as a per-packet charge.

|Scenario · ms|7 seed / both|2 seed / both|
|---|---|---|
|Free transport|5.172 / 1.104|0.658 / 0.226|
|Base wire, zero guard|335.27 / 327.60|172.97 / 167.85|
|Base wire, 1 ms each|413.27 / 379.60|217.97 / 201.85|
|Half baud, 5 ms each|1055.37 / 914.09|570.28 / 505.47|

These are sensitivity scenarios. On seven, both costs 169 μs more host time than fast. Fusion pays when 2810/baud + 26 × wait exceeds 0.000169 seconds. At zero wait the threshold is about 16.6 Mbaud. For one sparse nonterminal edit it saves four bytes and one exchange. Endpoint edits avoid launch already and gain nothing from fusion. A dense version saves 55/10 bytes and two exchanges on seven/two. Cold starts and stale recoveries pay for all loads and staging. Every additional forced reload substitutes the cold row for that version including the full horizon. At 100% invalidations the seeded schedule advantage disappears. No schedule reduces mandatory full result payload.

Priced uses a hypothetical 250 ns per edited seed versus one avoided 576/940 ns pair. At height one it uses the gross value of avoiding a Y at 115200 as a conservative decision to seed for these streams (even the smaller net saving after fusion exceeds all endpoint seed charges at base rates). No fit to held data. Plain was selected for upper, lower, dense, held1 and held3 on seven and dense on two. Extra clocks were 245/47. Neither bytes nor transactions improved over both. The fixed tariff omits variable routing and validation cost. Prefer the simpler seeded route pending repeatable evidence. Full recompute remains the cold or invalid-state choice.

## Next decisions

1. **A04 software first.** Benchmark a resident consumer of the repaired grid and the same computation on CPU. Y repeats a fixed body and cannot inject arbitrary version edits. Price narrower observations separately. A selected Q of j tiles costs 3+17j bytes, but cannot establish this complete shadow. A final-only workload could defer earlier Q replies only after redesigning seed acquisition and assurance. Neither is a matched result here.
2. **P01 conditional.** A 7×7 stream already returns 20,384 bytes of state alone. For a phase-only consumer, consider a lane-selective result frame with version and completion identity. It would require new parsing, buffering, failure semantics and a proof of coupling reconstruction. The present full observation contract rules out that saving. Defer silicon changes.
3. **H06 pending separate authorization.** Bind the exact H05-C image and source hashes from its profile and acquisition record, confirm PCB identity, corrected startup and reset scope, require exclusive port and complete status checks. Compare the same 17 inputs and both routes in independent sessions with matched telemetry. Timestamp writes, last reply and application return separately. Calibrate clock and capture USB gaps. Abort on unexpected bytes, identity or state disagreement. No physical run occurred.
