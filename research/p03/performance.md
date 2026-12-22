# Service economics

[Sweep](streams.csv) · [Per-version telemetry](activity.csv.gz) · [Arrivals](arrivals.csv.gz) · [CPU](native.csv) · [Projected times](costs.csv) · [Clock comparison](crossover.svg) · [Service chart](costs.svg)

## Latency accounting

The engine processes one admission at a time. In a no-stall Boolean trace with h active cohorts, number edges from zero. Edge 0 captures the frame, threshold and delta. Edge 1 applies the edit, including any invalidation and reseed. Edges 2 through h+1 evaluate, commit and publish. On h+2 the empty pending and flight certificate registers. On h+3 the sink captures the map, trip and status. A take on h+4 completes service, a total of h+5 edges. With h zero the four control edges and take still occur. An s-edge stall adds s to service. A new valid may be held across the stall and cannot be acknowledged until the next free edge. Init is the same zero-work path with n² phase clears. We count every consumed version. Engine debug is excluded from the required observation payload.

B2 and the V1 signed mode use the same schedule with 3h replacing h. First capture the clipped pair sum, then clip with bias, then compare and notify. New neighbor work samples one edge after commit. Successive active evaluations on a path are three clocks apart in B2, one in V1 Boolean. Already active sites can receive a new obligation on their commit edge. An edit in the fixed live design occupies n parallel sweeps regardless of scope. Its last sweep registers completion, saving one edge. It takes n+4 service clocks, or five on empty edits. The early control with the same pass cap tests whether any change could propagate. Its service is 4+max(1,min(h,n)) on these histories. A final deletion with no active sources still uses one dense check on the conventional path. This simple reduction defeats sparse latency here.

### Matched A08 control

16 versions including init, every site observed. Each P03 pair is busy / immediate service. Same rising-edge internal and falling-edge outer peer as P02. Compact Boolean words in binary7 carry every original bit of information in the admitted domain. Mixed always returns all 32-bit words and independently matches exactly.

|Side / job|A08|P01 busy|P02 busy|P03 mixed|P03 timed Boolean busy ns|
|---|---:|---:|---:|---:|---:|
|2 ranked|1095|53|85|85 / 101|—|
|2 cyclic|564|54|86|86 / 102|—|
|2 signed|1048|52|84|124 / 140|—|
|7 ranked|3871|85|223|117 / 133|1376.505|
|7 cyclic|2016|92|244|124 / 140|1458.860|
|7 signed|3626|99|265|265 / 281|—|

Ranked time falls 47.53% and cyclic 49.18% at 11.765 ns from P02. Even with take included, 133 vs 239 and 140 vs 260 clocks meet the target. The 7 signed mixed case still needs 67 three-clock groups and 64 control edges before its 16 takes. Side-two signed pays for the extra stages compared with P02 B1. Neither mixed P03 RTL count carries an achieved timing claim. The original signed CPU measurement of 1230.125 ns leaves 104.558 clocks, compared with P02's 3305.965 ns service. The new [historical benchmark rerun](control.csv) measured 1430.625 ns on the same case. The faster historical comparison stands. F0 incurred 176 cycles on P02's replay. Its new 20 ns fallback projects to 3520 ns. That interval includes P02 register service and lacks the new live task.

## Live workload

All data are deterministic synthetic benchmark fixtures. One zero initialization and 32 full raw frames per stream, every version observed. Seed 303 development, seeds 311, 313 and 317 held out. Per side, 44 streams and 1452 accepted records per engine, including 44 init. Jobs use fixed K toggles of an evolving bitmap, then independently draw new samples on the desired side of the threshold from −128, −1, 0, 9 or 10, 11, 127. Stable still changes raw bytes. Two and row coincide on side two. Loss and alternate are deterministic source histories across seeds. These trials are paired synthetic controls, not independent population draws. The original A08 subset cadence is checked by observing every version, with no count inflation. No additional live cadence is claimed.

The table gives held-out median service clocks, with immediate take. E is local event, F uses fixed rounds and A uses early completion. Side-two A and all side-eight entries are simulated RTL only. Last column gives the range of side-seven E clocks across the three seeds.

|Input pattern|2 E/F/A|7 E/F/A|8 E/F/A|7 E range|
|---|---:|---:|---:|---:|
|Unchanged threshold|165/165/165|165/165/165|165/165/165|165|
|Terminal singleton|197/197/165|197/357/165|197/389/165|197|
|Random singleton|213/197/181|224/357/192|231/389/199|223–234|
|Two toggles|223/197/191|233/357/201|234/389/202|223–238|
|n random|223/197/191|255/357/223|250/389/218|249–255|
|n contiguous, row-major wrap|222/197/190|252/357/220|276/389/244|251–256|
|Rank zero singleton|229/197/197|285/357/253|307/389/275|285–327|
|All sites|229/197/197|309/357/277|325/389/293|309|
|Alternate root|230/197/182|315/357/267|332/389/284|315|
|Last root loss|213/197/181|293/357/261|309/389/277|293|
|Random ring singleton|239/197/188|293/357/248|309/389/263|276–316|

Against F on an edited frame, E wins at h < n−1, ties at n−1 and loses thereafter. Seed 311 on side seven illustrates why K alone cannot decide. The terminal stream edits 1/49 each time and has 32 cone memberships. The rank-zero stream also edits 1/49 each time but has 896 potential memberships and 329 actual changes. Its 327 clocks approach F's 357. Against A, E ties unchanged streams and loses every changing stream. On 33 held-out side-seven histories the totals are 8512 / 11205 / 7464 clocks, or 10670 / 13363 / 9622 including the injected stalls. Side two totals 7146 / 6405 / 6082. Side eight totals 8779 / 12165 / 7730. No equal-clock scaling inference follows from the two placed parts.

The qualification threshold against F passes for side seven even with stalls. For seed 311, 265 vs 425 clocks becomes 3117.725 vs 5000.125 ns. A takes 233 or 2741.245 ns. The immediate E rate is 32/2317.705 ns = 13.81 million useful frames/s versus 16.48 for A. This charges startup. Warm terminal service is six clocks vs five. Implemented handshake excludes overlap. Stored service p50/p95 include init. Every stream has 33 responses, none dropped. One producer slot and one reserved consumer slot suffice only under backpressure. Offered spacing 0 means a continuously waiting source, and spacing 6 or 12 is measured from the last accepted request. Held requests delay subsequent offers. For the same E stream at spacing six the modeled held-edge total is zero without stalls, 66 with stalls. With stalls worst offer-to-take is 28 clocks. For independent arrivals sustainable mean load must fall below service capacity. An unstoppable one-frame-per-cycle burst of 33 begins with one accepted init and at most five more admissions through clock 32 on this no-stall trace. At least 27 frames then need external storage. No such FIFO is claimed.

## Work and software

Input density divides the number of changed threshold bits by n². The potential cone is the BFS union from those bits along legal edges, including the roots. Depth is maximum shortest distance from any edited root plus one, zero if empty. It can be much smaller than h. Changes compare consecutive settled answers. The independent oracle reconstructs every intermediate frontier. Application writes count changed phase enables plus unconditional clears, including writing zero again. Metadata is the union of active metadata conditions per site-edge, including held pending enables. It is an activity proxy, not an inferred physical flip-flop transition count. Notifications count enabled logical outgoing edges. The dense cores' matching change masks indicate potential fanout. Dense hardware need not deliver messages. Producer/sink registers and global control are in route resources and time, outside tile metadata. There are no retry queues.

On side seven, 15,242 E evaluations versus 145,971 A and 329,280 F yielded precisely 15,396 phase writes each including clearing. Active metadata counts were 29,547, 194,628 and 377,937 respectively. Side eight E evaluated 18,811 vs 207,680 A, with 19,146 writes each. The 64-site case demonstrates exact RTL functionality. No device fit, routing or clock is inferred. Input wiring grows as 8n², status-independent observation as n²+n, debug as 5n². Reset, edit detection and completion remain global. Increasing depth does not remove the final certification bubble.

[Native code](../../hardware/p03/native.cpp) uses GCC 15.2, C++20, -O3 -march=native, AVX2 signed threshold and packed shifts, with a direct column reduction and a second cached algorithm with a terminal fast path and adaptive stop. CPU 12 on an i7-11700, Linux, 61 GiB RAM, one thread, no frequency lock. Both methods check every result outside timing, batch 512 complete streams after six warmups with memory barriers, then separately time individual input-cold runs with cache-line eviction and fence before the timer. The cold input addresses are aligned. State starts afresh per stream and outputs are preallocated. Three processes × 31 samples per run, two builds. Native.csv retains 5th, median and 95th order statistics. CPU-dependent times vary with concurrent tools. Select the shortest warm median across runs and methods per history. Steady clock durations are in integer ns per batch. The comparison measures complete streams including threshold, bitmap propagation, trip and all output stores. It excludes process startup and oracle work. The CPU uses wider output containers and reads zero-padded frame rows for SIMD. There is no artificial CPU transfer.

The closest held-out event comparison is 2623.595 ns projected vs 276.994 ns measured (7, one, seed 317), 9.47× slower. That leaves only 23.54 clocks including service against 223 actually needed. No host latency H≥0 can improve that serial budget. On side two the closest gap is 73.22×. The hypothetical full-frame bit model charges 33(8n²+10) request and 33(n²+n+19) response bits, including the init slot, version, status and tick fields. Ready/valid and probes excluded. A bit-packed serial 1 Gbit/s link with no framing would add 15,741 ns on seven. The seed-311 leaf case then takes at least 18,058.705 ns plus H. No board link, physical elapsed time, power or energy has been measured.
