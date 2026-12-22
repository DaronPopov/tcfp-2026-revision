# Matched performance and negative controls

[Per-version ledger](ledger.csv) · [16-version totals](summary.csv) · [Transport sensitivity](budgets.csv) · [CPU batches](cpu/cost.csv) · [Fresh rerun](repeat/cost.csv). All workloads are synthetic. Timestamps in nanoseconds unless labeled. The ledger stores one instance of each cadence-independent history. Observation remains after every transition or every fourth. Both schedules settle every version.

## Clocks and activity

A08 and P01 numbers below are recorded digital clocks. B1 is a registered P01. B2 adds two arithmetic buffers and valid bits. FIXED evaluates every site for n rounds with a timer, independent of dirty state. Each entry for P02 is inclusive busy / full immediate-take clocks. Held-out seed base 828, each of 16 versions observed. Init and deletion recovery are charged. No external reset in these windows.

|Side / job|A08 busy|P01 busy / service|B1|B2|FIXED|B2 evaluated / writes / metadata|
|---|---:|---:|---:|---:|---:|---:|
|2 ranked|1095|53 / 69|85 / 101|127 / 143|80 / 96|36 / 24 / 150|
|2 cyclic|564|54 / 70|86 / 102|130 / 146|80 / 96|32 / 42 / 136|
|2 signed|1048|52 / 68|84 / 100|124 / 140|80 / 96|40 / 35 / 158|
|7 ranked|3871|85 / 101|117 / 133|223 / 239|160 / 176|285 / 243 / 1216|
|7 cyclic|2016|92 / 108|124 / 140|244 / 260|160 / 176|175 / 427 / 823|
|7 signed|3626|99 / 115|131 / 147|265 / 281|160 / 176|591 / 504 / 2136|

One rank opportunity consumes one B1 or three B2 clocks. B2's work latency is 3h plus four fixed edges. Per-event median / nearest-rank p95 busy clocks on side seven are 10/25, 11.5/28 and 20.5/25. On side two they are 7/10, 8.5/13 and 7/10. With sixteen versions the p95 is also the maximum. The signed 7×7 run includes 67 active cohorts, 201 pipeline clocks, 64 control and register clocks, then 16 takes. Injected stalls bring that to 311. A permanently stalled sink has zero sustainable progress. No overlapping initiation interval has been assumed.

B2 beats A08 busy clocks by 17.36×, 8.26× and 13.68× on side seven. The single-input subsets retain 73, 182 and 104 application enables against 4606, 2401 and 4214 whole-tile legacy receipts. B2 matches P01 phase masks at every publication and still loses the retention objective. Even B1 adds 32 busy clocks per stream. B2 signed side seven takes 265/99 = 2.68 times P01 busy clocks. No frequency assumption enters that failure.

Writes include n² assignments on init and each ring rebuild. Subtract those before computing unchanged evaluations. For example, seven-side ring has six clear batches, hence 427−294=133 change writes and 42 unchanged evaluations. The metadata column counts the union of tile-level control enables on each edge. It excludes arithmetic buffer data, probes, controller, request and response banks. Each B2 evaluation additionally enables two 32-bit arithmetic stores. Empty slots do not enable those data registers. Enabled phase fanouts are counted by sender, times one on rings and two otherwise. No per-link traffic queues exist. Arm changes on gate edits are separate. FIXED publication counts denote would-be enabled fanouts only. The comparator directly reads neighbor registers. Its reported phase writes are reconstructed by exact synchronous equivalence to P01 including zero-width frontier tails. FIXED has 5488 evaluation opportunities on side seven and 128 on side two. Even with wasted activity, the simpler timer shortens service against B2. The seven-side comparator is RTL only. Neither dynamic switching power nor a hardware speed advantage follows.

## CPU and system boundary

We reran the unchanged native [benchmark](../../algorithms/spatial/dynamic/bench.sh), compact ablation, host harness and [analysis](../../algorithms/spatial/dynamic/analyze.py). Linux x86-64 i7-11700, core 12, one thread, GCC 15.2 C++20 -O3 -march=native. The first and fresh runs retain three independent processes of 31 timed batches after four warmups, steady clock, consumed outputs and compiler barriers. CPU frequency was not locked. The repeat overlapped background implementation activity and was slower. Fresh warm medians for 7 ranked, cyclic and signed were 235.96, 189.81 and 1346.38. First medians were 206.54, 165.16 and 1230.13. Use the faster matched measurement in budgets.csv. The first 7 signed p05–p95 interval is 1211.81–1366.5. Medians describe throughput per whole resident stream. Cold-state stress evicts generic states outside the timed region. It does not price a CPU process launch. The warm compact Boolean path and signed dirty worklist beat the tested generic alternatives. There is no separate end-to-end host measurement for P02. Old host and wire columns under cpu/ belong to A08.

P01's archived 1264.1875 ns allows 107.4533 clocks at its failed 11.765 ns target. The ideal periods for 99 and 115 clocks are 12.76957 and 10.99293 ns. In contrast, 281 clocks against 1230.125 ns require 4.37767 ns before any other costs. Even the 147-clock B1 on side seven would require 8.3682 ns. No measured routed frequency is inferred. The suffix target in summary.csv always means nominal sensitivity.

One full request uses 34n²+12 data bits including masks, mode, query, init and expected epoch. Completion has 19 status bits plus 32n² phase bits. The synchronous link has no byte encoder. At 7×7, a packed request takes at least 210 whole bytes, status and phases 199 bytes separately rounded as one response, versus seven useful Boolean bytes or 196 useful signed bytes. Delivering every phase vector means 52,240 payload bits over 16 versions before padding or framing. Every fourth reduces that hypothetical payload to 33,424 bits while still checking every status. The wide implementation drives the complete result on every response. At 2×2, the corresponding widths are 148 and 147 bits. In a serialized, nonoverlapping model the cost is C·p + payload/rate + H where H covers packing, validation and waiting. A 1 Gbit/s link adds 52.24 μs on the full 7×7 trace alone. With R the CPU time, the necessary period is (R−H)/C only for R>H. No amount of free communication turns any tested closed design into a CPU winner.

## Selected core service cost

One stream includes initialization and 15 edits. Times are ns for 16 immediately drained responses. Device numbers multiply simulated clocks by the passing STA constraint. The final column adds modeled bit serialization at 1 Gbit/s with no framing, overlap or software. It is an optimistic sensitivity point.

|Core and task|Service clocks|Device ns|CPU ns|Device / CPU|Serialized ns|
|---|---:|---:|---:|---:|---:|
|2 B1 ranked|101|2020|66.69|30.29|6740|
|2 B1 cyclic|102|2040|61.52|33.16|6760|
|2 B1 signed|100|2000|186.44|10.73|6720|
|7 B2 ranked|239|2811.84|206.54|13.61|55051.84|
|7 B2 cyclic|260|3058.90|165.16|18.52|55298.90|
|7 B2 signed|281|3305.97|1230.13|2.69|55545.97|

At 11.765 ns the last row allows 104.56 clocks before any other work. Even an ideal zero-cost response would leave 265 busy clocks. Hiding all sixteen take edges would save only 5.69 percent of service time. A second snapshot bank would need at least another 1,568 phase bits plus status and ownership state. With the present serialized events there is no evidence that extra storage would recover parity. The small B1 already takes less time than B2. The fixed alternative uses the same handshake and serial recovery, achieves 1,920 ns on side two, and has no qualified side-seven period. These comparisons support deferring more pipeline stages and response buffering.
