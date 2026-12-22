# P03 · Integrated event processing and sparse execution

**The integrated event processor met timing. The early-stop stencil was faster and smaller on the 7×7 benchmark.** Preserve P03 as an experimental architecture. For this application, prefer the early-stop design for on-chip comparison and native CPU software for host-resident inputs. Defer physical integration.

[TR-017](../../docs/pdf/TR-017.pdf) · [Source](../../docs/publications/TR-017.tex) · [Frozen plan](plan.md) · [Protocol](contract.md) · [Proofs and counterexamples](verification.md) · [Performance](performance.md) · [Gate ledger](gates.md) · [Run locally](../../hardware/p03/README.md)

## Decision

|Question|Finding|
|---|---|
|A · Does useful integration close?|Yes. A real threshold and change detector drives a network and a column interlock consumer. Both live cores met original periods and the 100 ps guardband at the specified internal interface.|
|B · Did latency improve?|Yes for Boolean replay. On 7×7 the two 16-version compute windows dropped from 223 to 117 and 244 to 124 clocks at 11.765 ns. Signed mixed simulation remained at 265. No new mixed timing claim.|
|C · Is sparse maintenance preferable?|Only against fixed-length rounds on 7×7. The all-sites early-stop design won every changing held-out stream and tied unchanged streams. It used 32 fewer LUTs. Selective activity did not produce fewer application writes or a speed advantage against the stronger hardware control.|
|Is the CPU competitive?|It was faster on every held-out task. The closest 7×7 event result took 9.47 times the measured native CPU median before transport. The early-stop minimum gap was 8.11 times.|
|Does 8×8 change the conclusion?|No. RTL simulation preserved the ordering. There is no placement or frequency evidence at this size.|

On the predeclared 7×7 singleton terminal stream, the event engine completed initialization and 32 frames in 197 clocks, the fixed sweep in 357 and early exit in 165. The corresponding projections are 2.318, 4.200 and 1.941 μs. With the same deterministic sink stalls the event design still beat fixed rounds across all three seeds. This is the narrow O-SPARSE result. Against the best matched control the broader sparse latency hypothesis fails. The event path saves evaluations while paying a separate completion clock. Eliminating that edge could at best tie early termination on this regime before new timing costs. The smallest useful future test would require a real upstream workload with more expensive local evaluations and a separately specified activity or throughput objective. There is no evidence here for an automatic P04 or H06.

[Service clocks by regime](crossover.svg) · [Dependency depth, cost and resource tradeoffs](costs.svg) · [Measured and estimated stream results](costs.csv)

## Routed evidence

Vivado 2025.2 build 6299465. Slack and periods in ns. All successful rows have zero TNS/THS, all routable nets completed, zero routing errors, zero DSP and block RAM. No clock sweep or Fmax estimate. The two device sizes use xc7a35tcpg236-1 and xc7a200tfbg484-1 respectively.

|Profile|Period|Setup|Hold|LUT / FF|Scope|
|---|---:|---:|---:|---:|---|
|[Event 2](event2/timing.rpt)|20|5.546|0.150|138 / 101|Live|
|[Fixed 2](sweep2/timing.rpt)|20|5.527|0.181|131 / 101|Live|
|[Event 7](event7/timing.rpt)|11.765|0.974|0.130|1269 / 650|Live|
|[Repeat 7](repeat7/timing.rpt)|11.765|0.974|0.130|1269 / 650|Independent same-strategy build|
|[Fixed 7](sweep7/timing.rpt)|11.765|1.386|0.146|1188 / 650|Live|
|[Early 7](early7/timing.rpt)|11.765|1.350|0.125|1237 / 650|Live|
|[Binary 7](binary7/timing.rpt)|11.765|1.416|0.154|1092 / 644|Full Boolean replay|
|[F0](f0/timing.rpt)|11.765|−0.784|0.143|9053 / 6649|Inherited P02 mixed comparator, FAILED|
|[F0 alternate](f020/timing.rpt)|20|3.728|0.143|9053 / 6649|Relaxed original route|

F0 missed 1,736 setup endpoints, TNS −358.196 ns. A site 37 sender gate fed site 44 phase bit 12 enable through 12.260 ns including 6.085 ns of routing. The slower route preserves the source and placement. It does not establish closure at 11.765 ns. The comparison of live event and early profiles holds protocol, input width and numerical semantics fixed. The large reduction in area relative to F0 reflects Boolean specialization as well as architecture.

### Coverage and interface limits

Each new implementation includes the banks, debug ports and synchronous loop in a single out-of-context route. Client launch on falling edge with 0–1 ns delay and capture on falling edge with 1 ns setup and zero hold follow the [contract](event7/actual.xdc). Only that edge is used. TIMING-18 flags the unused outer edge. CFGBVS-1 and missing HD.PARTPIN_LOCS pertain to the absent board and partition interface. Full placement with a separate physical source and sink is unqualified. No false or multicycle paths. Both slow and fast corners analyzed for min and max, no unconstrained internal endpoints or partial I/O delay coverage. One clock, no CDC requirement. No generated clock.

The [path inventory](event7/paths.csv) and [fanout](event7/fanout.rpt) show the distinction between global release and internal rule timing. Delayed reset release to ready limits setup (2.900 ns data delay). Tag bit zero to tile 1 pending is the worst register path, slack 2.442 ns with 7.385 of 9.268 ns in routing. Empty detection to run has 6.100 ns slack. Worst paths to frame, delta, trip and response have 1.865, 1.535, 1.695 and 3.065 ns slack. Engine reset logic drives 277 loads and the design uses 10 control sets. The earlier P02 6,556-load cone belonged to a wider mixed configuration. Port narrowing and registered reset distribution both changed. No isolated reset speedup is attributed.

Of 405 nonclock inputs on event7, 356 have timed paths. The 49 absent starts are precisely the unconnected low bits of the 49 byte inputs, verified against the routed netlist by timing.py. All 322 outputs are covered. Small profiles similarly cover 41 of 45 inputs and all 47 outputs. Binary7 covers all 161 inputs and 266 outputs. See [clock checks](timing.csv), per-profile io.txt, starts.txt, exceptions.rpt, disabled.rpt, method.rpt.gz and sets.rpt.gz. Raw hashes identify external reports and checkpoints. Archived excerpts trim vendor banners and long constant-arc listings.

### Verification and reproducibility

[Netlist records](netlist.csv) cover 1,452 transactions each on synthesized and routed event2/event7, both full SDF pilots, both routed fixed controls and routed early7. Binary7 passed the 666 applicable Boolean transactions. XSim reported successful annotation at the DUT. Tool-controlled SDF selection, no independent per-arc percentage or exhaustive min/max timing simulation. The warning about the N override on glbl leaves the bench parameter and fixed DUT size intact. The compiler environment warning did not prevent execution. P02's separate mixed SDF timeout after 12 rows and [primitive discrepancy](lut.txt) stand.

The first scratch export exceeded tmpfs quota. Its partial copy, interrupted route and 8×8 early test were set aside. New jobs used disk scratch and reran both affected tests. The authoritative scratch parent is ~/.cache/tcfp-p03/verified. No partial output was used. The post-run checks include all profile raw hashes. The primary and fresh RTL simulations reproduce the same two small-size and seven-size records. Only side seven event placement was repeated and the same strategy yielded identical totals. No alternate seed assurance. See [delivery scope](gates.md) for remaining limitations. These trials do not close physical clock, startup, PCB, reset, power or board timing debt.
