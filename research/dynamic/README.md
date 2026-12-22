# A08 · Does dependency maintenance justify P01?

**Defer P01.** On seven directed rings of seven sites, preparing the source masks and change flags ahead of time removed 68.4% of a strong CPU implementation's time. Yet the whole CPU job took just 170 ns. Frozen execution needed 23.72 μs at the A200T constraint before charging a single byte. Spatial coupling correctly carried changes but left event interpretation and deletion recovery on the host.

[TR-014](../../docs/pdf/TR-014.pdf) · [Source](../../docs/publications/TR-014.tex) · [Reproduce](../../algorithms/spatial/dynamic/README.md) · [Gates](gates.md) · [Design](design.md)

![Event maintenance, observation cadence and break-even budgets](cost.svg)

## Results per 16 versions

Held-out seed base 828, observation after every version. CPU is measured hot batched time per stream. Busy counts are digital simulation. Compute uses nominal 20 ns H05-C or constrained 11.765 ns A200T-P1. Complete is an optimistic serial projection in an established exclusive session. Commands compare issued instructions against running the full depth on each effective change.

|Side and task|CPU ns|CPU saving in ablation|Commands / full|Busy clocks / affordable|Compute μs|Complete ms|Every fourth ms|
|---|---:|---:|---:|---:|---:|---:|---:|
|2 reach|66.54|40.2%|46 / 56|1095 / 3.33|21.90|160.63|86.64|
|2 ring|63.27|25.3%|24 / 24|564 / 3.16|11.28|173.37|99.39|
|2 flow|199.00|undetermined|44 / 56|1048 / 9.95|20.96|167.97|94.01|
|7 reach|212.74|55.3%|158 / 196|3871 / 18.08|45.54|201.72|72.98|
|7 ring|169.93|68.4%|84 / 84|2016 / 14.44|23.72|243.11|114.32|
|7 flow|1377.31|undetermined|148 / 196|3626 / 117.07|42.66|212.16|83.42|

[All streams and tails](cost.csv) · [Independent build](repeat/cost.csv) · [Version ledger](events.csv) · [Encoded traces](rtl.jsonl) · [Synthetic events](streams.jsonl)

## Workloads and correctness

Each stream starts at zero. The host retains biases and outgoing flags. Admitted events replace distinct tuples simultaneously at a logical boundary while execution is idle. A serialized placement followed by completion implements this under exclusive access. Observations deliver the entire phase vector or its Boolean bitset at one-based multiples of 1 or 4. Other versions still settle. The audit checks each command. Seeds 808+n and 828+n share scripted patterns including empty, concentrated, widespread and alternating changes. Cadence duplicates inputs. The 384 version observations in the laboratory include repetitions.

|Family|Graph and reference|Realization and limits|
|---|---|---|
|A fault influence|Least set reached by BFS from active sources. North-only cyclic columns, or incoming north and west on a ranked torus.|Saturated Boolean addition is native. Source activity and paired outgoing cuts are host supplied. Cyclic deletion requires invalidation in this schedule.|
|B pinned difference constraints|On a path, x₀=0 and successive differences fix all labels by induction. An end pin must agree. Closing a cycle requires zero sum. [Tests](controls.txt) include changed pins and edge labels.|Host consistency test. Word addition can propagate bounded labels. No demonstrated general comparison, conflict status, work queue or interval solver in the frozen instruction path. Rejected for native benchmarking. No solver speed claim.|
|C signed dataflow|Topological evaluation of clip(clip(N+W)+bias) with disabled senders contributing zero. Branches and merges count paths with ordered saturation.|Two global commands per rank. Host discovers earliest changed rank. No task compaction. Even a change hidden by clipping can trigger work.|
|D persistent delay|[A07 delay bank](../bounds/README.md) with externally supplied events, bounded time steps and selected observations.|Replayed as control. Eight commands, 192 busy clocks on each profile. No independent sensor source or asynchronous progression.|

### State and dependency argument

The two [profile closures](../../hardware/profiles) pin hardware/rtl/core/tcfp_core_tile.v, tcfp_opcode_alu.v and tcfp_coupling_unit.v in that directory, with hardware/rtl/io/tcfp_cmd_interface.v and hardware/rtl/top/tcfp_toroidal_array.v for A200T and TCFP-H05/C/profiles/H05-C/rtl for H05-C. See also [emulator](../../software/emulator/src/model.cpp) and [program construction](../../algorithms/spatial/dynamic/work.py). Each 16-byte tuple has phase, field, coupling and bias. Total lane storage is 64 or 784 bytes. L loads whole tuples with address 16r+c, zeroing phase and coupling at replaced sites. Q returns all four lanes per requested tile. Program depth defaults to 512 32-bit entries. Only one or two words are uploaded and repeated up to n times. All tiles sample prior state, commit and retire behind a barrier. Opposite neighbors coincide on side two. Only one of each opposite pair is enabled.

Rank is (row+column) mod n. Rank n−1 senders are disabled, so wrapped south and east arcs strictly increase rank when enabled. In 0x44A, phase times field 0 or 65536 is exactly zero or identity in Q16.16, even at signed extremes. In 0x4E8 sampled coupling plus bias overwrites phase. Incoming unit weights and zero other taps give the stated order. Scratch coupling need not survive the next sample. For Boolean raw 0 and 2147483647, saturating sum is zero exactly when all terms are zero. This establishes OR only on that domain.

After each completed event require exact biases and flags, phase equal to the unique ranked evaluation or least ring closure, and a valid resident configuration. Initially all outputs vanish. For any admitted history and next edit let h be the minimum edited rank. Lower ranks retain correct values because their input sets are unchanged. The next round settles h, and induction settles through h+j−1 after j rounds. Thus n−h suffices even on deletion. Empty changes preserve the invariant. Outside the forward closure in the union of old and new edges, no changed value can enter. The laboratory counts that cone independently. More generally the k-round input cone is the union of predecessors' (k−1)-round cones plus local events at each corresponding time. Agreement implies equal output by induction using the same transition. This says nothing about earlier hidden inputs still in the cone.

On rings each round ORs the prior northern phase with local source. Starting clear, n rounds include every source in that column. With insertions any surviving old true is supported in the new closure, and the same n rounds suffice. On any removal the host reloads all tuples with phases zero. Clearing only the removed source leaves 1 or 6 stale true sites after n rounds on a formerly active column. With no sources, all true is a fixed point and a lone true rotates. Monotone OR does not ensure inflationary evolution from arbitrary state. A fresh source requires n rounds for the last site under this launch convention. The [Lean audit](axioms.txt) covers abstract ranked repair, history locality and finite Boolean cases. The concrete refinement and repeated-event argument above depend on the stated encoding. Z3 checks the bounded ring horizons with solver trust. No full RTL proof.

Malformed replies abort. A stale, well-formed Q can pass parsing and fails independent audit. If session identity or completion is uncertain, invalidate, recover a verified idle session and rebuild from authoritative inputs. No retry was timed. No freshness or atomic multi-write guarantee beyond the session assumptions.

## Attribution and cost

The [native harness](../../algorithms/spatial/dynamic/bench.cpp) compares recomputation, dirty masks, generation counters and bitsets. The fastest measured Boolean implementation packs sources and flags into words, collapses cyclic columns by shifts or propagates a ranked bitset. Signed flow favors the dirty worklist here. The [paired ablation](../../algorithms/spatial/dynamic/ablate.cpp) supplies prepared masks and change flags to the identical propagation and output path. The removed work includes edit decoding, loads and bookkeeping. Their effects overlap. No independent cycle attribution to individual instructions follows. Only full event handling competes with the device.

The compact ring median saving was 68.412% and 68.386% across builds, fifth percentiles 63.37% and 64.61%. Ranked 7×7 passed the median test with 55.34% and 55.12%, but its first fifth percentile was 49.41%. Generic bookkeeping exaggerated small-grid effects. The compact 2×2 cases miss the threshold. Evicting persistent state alone gave no solid dominance evidence for flow. Other flow overhead remains unresolved. No hardware counters. One thread suffices for 4 or 49 sites. Warm batches measure throughput, with fenced cold-state stress excluding eviction itself. Inputs remain warm. The cold Boolean column compares generic method 0 against itself. Three processes each contribute 31 timed batches after four warmups. Order alternates in paired batches. Compiler barriers and output checks guard consumption. Pooled tails describe repeats on this machine, without population confidence claims.

The device pays first configuration, upload and placement. CPU begins at a ready empty state. Both receive the same event lists. Host software times planning, encoding, prebuffered reply checks and output conversion. The [accountant](../../algorithms/spatial/dynamic/analyze.py) adds busy time and ten serial bits per byte at 115200 or one bit per 109 constrained clocks respectively. No overlap, USB delay, session negotiation, retries or physical timing inferred. One extra ms per transaction is a sensitivity case. Setup costs 42 bytes plus four per program word, L costs three bytes plus 17 per loaded site, Y costs 15, full Q costs 3+17n². Issue spans are 21 clocks for multiply and 20 for add, separated by 3 or 4 clocks respectively by profile. Each nonempty launch adds four outer clocks. Every command commits n² sites. In held-out 7 reach, 346 cone memberships and 194 changed phases accompany 7,742 receipts. Ring required six placements including initialization and five deletion recoveries. Fewer queries save bytes without changing busy time.

## Decision

For a stream with host and wire cost H and clock period p the budget is (CPU−H)/p. The table grants H=0. Even the best relative case here, 7 flow, needs about 31 times its budget. The repeat narrows it to 106.56 clocks. No measured cadence gives a crossover. A07's separate [construction control](../bounds/sensitivity.csv) gives 2194.38475 ns / 185 / 11.765 ns = 1.0082 clocks per block versus 337. That budget belongs to summaries only.

At 7 ring the serial model serves 65.8 events/s on average. A burst of B simultaneous events needs B slots including service. Given a bounded service time S and no backlog, the tail waits through at most B·S including service. The trace maximum excludes unbounded host waits. A mean arrival rate below service capacity alone guarantees no deadline. Without a direct producer, arbitrary injection or preloaded answers, north-only propagation from a fresh source to its farthest successor needs six communication hops. Two inputs differing only at the source remain indistinguishable there before then. Running six hops for each of 14 effective changes would cost 84 clocks even at one hop per clock, above a 14.44-clock stream budget. Some changes need less work. This is conditional on retaining that propagation strategy.

|Paper option|Cost and falsification condition|
|---|---|
|Dirty bits, selective commits, queues|At least 49 pending bits or 294 index bits for 49 six-bit slots before payload, version and duplicate suppression. Queue ports, arbitration and deletion invalidation require verification. Suppressing writes alone leaves global timing.|
|Fused rule or regional barriers|Preserve both clips, snapshot epochs, feedback and commit order. Extra routing, simultaneous operand ports and arithmetic timing are unpriced. Compare a dedicated Boolean column reduction or conventional stencil/worklist first.|
|Compact egress|Seven useful bytes per 7×7 Boolean output versus 836 bytes for full Q with request. Packing helps traffic alone. Free communication already fails.|

[A07 resources](../bounds/decision.md) record 112636/133800 LUTs and 637/740 DSPs with 38 ps setup slack on A200T, 11605/20800 and 52/90 on H05-C. Incremental LUT, DSP and frequency effects are unknown. Preserve TCFP as an experimental spatial architecture. Reopen only for a necessary producer with bounded arrivals, a verified exact workload and maintenance bottleneck, and a conservative routed-resource and service budget beating the best matched conventional approach with margin. No A09, H06 or implementation authorized.
