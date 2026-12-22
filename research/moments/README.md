# A06 · Answering later calibration queries without the samples

**One load supplies two useful terminal values.** The spatial program saves the signed sum while it reduces the squares. Host merging produces exactly the information needed to score any later constant calibration target. On 257 synthetic channels, the joint 7×7 route cuts total traffic from 359,768 to 179,933 bytes against two fresh loads. A CPU produces the same summary in 5.64 μs. The modeled device work alone takes 733.49 μs.

[Run it](../../algorithms/spatial/moments/README.md) · [TR-012](../../docs/pdf/TR-012.pdf) · [Scope and gates](gates.md) · [Original experiment contract](contract.md) · [Cost table](cost.csv)

## What the representation replaces

For channel samples x, store S = Σx and E = Σx². The final answer for a later signed 16-bit target c is E − 2cS + Tc². Targets 0 and 1 recover E and S given T. Thus equality of all answers is equivalent to equality of both moments for each channel. This also suffices for mean, variance and squared RMS, with denominators in TR-012. The maximum loss is at most 29×49152², well inside signed 64 bits. Integer counts use a common scale 1/256. Zero length is invalid. With one sample variance around its own mean is zero and sample variance is undefined.

M061 is big endian, magic M061 (domain, query family and scale), uint32 caller generation, uint16 D and T, followed by D ordered pairs of int32 S and int64 E. Channel IDs are fixed ordinal positions. Shape and generation are independently expected. The profile is irrelevant after exact conversion. The same bytes work across both profiles. At D=257,T=29 this is 3,084 value bytes plus 12 header bytes versus 14,906 sample bytes, a 4.81× reduction. At T≤6 this format grows. Each query returns 8D bytes on the host. No raw fallback, descriptor cache or undisclosed mask. No raw data is needed after final construction for these queries.

|Question|Classification and witness|
|---|---|
|Whole-window squared errors|Exact. Each channel can be evaluated independently. The test uses a common later target for all channels.|
|Aligned unions of time blocks|Exact if individual block pairs and true counts are kept. This costs more. M061 keeps only totals.|
|A05 pair threshold|Energy gives a conservative rejection bound. Against [1], [1] and [−1] have opposite dot products. Against [1,1], [1,1] and [1,−1] give magnitudes 2 and 0 at equal energy. Scale by 512 to hit the A05 decision boundary.|
|Joint moments for pair dots or arbitrary slices|[1,0] and [0,1] collide but their products with [1,0] differ. Storing all 33,153 upper triangular Gram entries at 8 bytes would take 265,224 bytes before metadata.|
|Rolling replacement|Deleting the first entry of those two windows leaves different energies. With externally known outgoing u and incoming v, add v−u and v²−u² to the pair. A FIFO for arbitrary future evictions retains up to the entire raw window. No incremental speed claim.|
|Arbitrary linear queries|Coordinate projections recover X. Exact support needs at least 32769 raised to DT distinct states. For the loss family constant rows alone force at least 32769 raised to D.|

## Source and live ranges

The [frozen capability table](../features/contract.md) applies to [7×7](../../hardware/profiles/A200T-P1.json) and [2×2](../../hardware/profiles/H05-C.json). Full state occupies 784 or 64 bytes. Effective raw capacity is 98 or 8 bytes. Initial L writes all lanes including a duplicate, zero padding, and address 16r+j. Each block covers n consecutive times vertically and n channels horizontally. Quotient and remainder on both axes give unique coverage, with no halo. Periodic north is the only unit tap. On 2×2 its south alias contributes zero. The host sets B once. All words use one micro iteration, four selectors, fresh sampled coupling and the all-tile barrier. No division, branch, busy write, mode change or internal configuration write is required. The fixed 512-word memory and 16 batch descriptors accommodate a single descriptor per launch with repeat one. Repetition evolves state. It cannot supply another input.

|End of operation|Phase|Field|Coupling|Bias|
|---|---|---|---|---|
|Load|256x|0|0|256x|
|50A square to field|preserved|x²|north|preserved|
|4E8 repeated n−2|scaled partial|preserved|north|local input|
|7E8 add to bias|held|preserved|north|terminal 256S|
|41B copy field|x²|preserved|north|held|
|468 repeated n−1|terminal E|x²|terminal E−x²|terminal 256S|

These observations concern the bottom row. Earlier rows can contain wrapped terms. Signed shift of (256x)² by 16 is exact. The maximum magnitude of every partial scaled sum is 29,360,128 and every partial energy is ≤1,879,048,192. Thus saturation is inactive. Full int16 would allow two −32768 squares to exceed signed maximum. Adding independently clipped blocks can change results. Arbitrary fixed-point squares can vanish under truncation. The physical model and proof boundary are in [gates](gates.md).

R0 fresh uses 4E8 repeated n−1, then a second load and A05 70A,43B,4E8 repeated only for the adds n−1 times. Both bodies share one upload. R1 staged splits the table after 7E8 and preserves lanes. R2 joint launches once. R3 streams the R2 body before each eviction. All paths load 2n program words. For a cold stream B and P together cost 42+8n bytes including responses. Warm L costs 3+17n², Y costs 15 and Q for m real terminal tiles costs 3+17m. R0 uses two of each, R1 adds one Y to R2. R2 uses one of each. Z would return every loaded site. Cumulative Q tuple payload on the large joint window is 20,560 bytes at side seven and 61,680 at side two. Even the smaller reply stream exceeds the original input. No byte count assumes a lane-select read.

## Time and movement

|257×29 route|Request / reply|Transactions|Modeled busy clocks|Host build μs|
|---|---:|---:|---:|---:|
|7 fresh|316426 / 43342|1112|62345|584.42|
|7 staged|160296 / 22412|742|62345|304.85|
|7 joint|158261 / 21672|557|62345|302.81|
|2 fresh|328976 / 146582|11612|183825|588.10|
|2 staged|185801 / 81032|7742|183825|358.83|
|2 joint|164516 / 73292|5807|181890|330.82|

The 185 or 1,935 blocks each retire 14 or 4 commands with 49 or 4 tile receipts per command. Joint input placement is 185 or 1,935 complete loads, fresh doubles that. Fixture issue spans sum to 329 versus 333 clocks at side seven and 87 versus 90 at side two for two launches versus one. Excluding host gaps, busy edges give 337 versus 337 and 95 versus 94. Timing extrapolation uses these busy spans for larger streams, never the H05 historical retirement rate.

[Native batches](host.csv) on a Linux i7-11700, one thread pinned to logical CPU 3, g++ 15.2 C++20 -O3 -march=native, compiler vectorization enabled. Columns are case, method, loops and eleven steady_clock batch durations in ns after two warmups. Divide by loops for a hot job. Fixed order, no frequency lock, preallocated hot arrays. Compiler memory barriers protect output stores and all results are checked after timing. Data generation, file I/O, allocation, isolated audit process and golden comparisons are excluded symmetrically. Inputs are already admitted int16 windows. C++ packs and checks the actual request stream against fixtures outside the timer, with packing, reply parsing, success checks, terminal sanity checks, merging, serialization and summary validation inside. Prebuffered replies and requests take the table's byte counts as logical storage during replay. Intermediate host sums use two seven-entry int64 arrays. The query API receives immutable serialized Z and public targets. Output storage is 8DK for the batch. Direct uses raw only. Process startup is outside the native timing contract.

[Cost model](../../algorithms/spatial/moments/cost.py) adds disjoint median build and query intervals to busy clocks times nominal period and 10 bits per serialized byte in both directions. See [transport assumptions](../features/method.md) for 115200 baud and 50 MHz on H05-C and 109 clocks per bit at hypothetical 11.765 ns on A200T. Add 1 ms per transaction for the guard scenario. At bandwidth multiplier b divide only wire time by b. Startup, USB, retries and any additional wait are outside this established-session projection. A compatible warm window can omit B/P, never a new input load. The host timings include cold packet formation. Ambiguity requires a new verified session and full reconstruction.

|Targets K|Raw μs|CPU build + query μs|Joint 7 zero wire μs|Joint 7 nominal s|
|---:|---:|---:|---:|---:|
|1|1.93|6.15|1036.80|2.30847|
|8|15.39|9.61|1040.26|2.30847|
|64|128.72|39.06|1069.71|2.30850|
|256|500.95|139.48|1170.14|2.30860|

The measured CPU crossover lies between tested counts 1 and 8. At K=64 the dense case also favors CPU summaries (9.57 versus 28.70 μs), while the 8×8 fixture favors direct (1.11 versus 1.24 μs). No joint crossover with direct was observed up to 256. Against CPU construction the downstream cost cancels for every K. The device projection remains slower even with zero wire and free host work. A04 tiny hot kernels and A05 threaded pair screens have different output and batch contracts.

## Decision

Defer P01 implementation. To compete here the entire 185-block path must fit about 5.64 μs before identical queries. At the digital constraint even free I/O allows only 2.59 clocks per block on average versus 337. A terminal FIFO alone cannot solve this. A future feasibility study would need streaming, parallel exact signed and square accumulators with generation and valid-count metadata. Budget at least 34 signed bits for full-window unscaled energy if signed, and verify backpressure, padding, overflow, ordering and legacy command equivalence. Area and timing risks include multiplier replication and routing. No viable narrow change demonstrated. A07 would merit consideration only with samples already resident for another necessary task and a measured marginal budget. Defer H06 pending separate image authorization, startup and isolated-reset evidence, calibration and matched CPU outputs.
