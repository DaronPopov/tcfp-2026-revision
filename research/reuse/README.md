# A02 · What does a completed grid remember?

**A previous solution supplies both a boundary and the first update.** The A01 recurrence leaves the final parent aggregate in the coupling lane. When one bias changes, preserving earlier phases allows a shorter downstream repair. If the host also uses the previous coupling to seed the changed phase, one further global round can be omitted. Both methods reproduce the full ordered result, including at clipping boundaries, within the fixed layouts and state contract below.

[Run the example](../../algorithms/spatial/reuse/README.md) · [TR-008](../../docs/pdf/TR-008.pdf) · [Study design](protocol.md) · [Formal and qualification ledger](gates.md) · [Measured pairs](paired.csv)

## What actually persists

|Boundary|Available state and constraint|
|---|---|
|Tile register|Four signed Q16.16 words, low to high phase p, field F, coupling C, bias b. Each loaded tile is replaced as a 128-bit unit. Each micro command commits all lanes, including unchanged values. The legacy field-retain branch does not apply. See [tile](../../hardware/rtl/core/tcfp_core_tile.v) lines 37–45 and 81–92.|
|Array|Snapshot old neighbor phases, N,S,E,W, with common directional weights. The 2×2 north and south ports alias, as do east and west. North and west still differ. Registered samples serve the current command only. All participants report before the next issue. No independent site issue or retained dirty mask. [Barrier](../../architecture/contracts/cycle-and-snapshot-contract.md) and [layout definitions](../../algorithms/spatial/portfolio.py).|
|First issue and first retirement|A fresh run loads (0,F,0,b). An edit loads only the addressed tuples. Word 044a multiplies p by F with arithmetic shift by 16 and clipping. It also refreshes C from the old phases. This intermediate C is not the certificate. The mask cuts outgoing phase dependencies during the next sample. It does not suppress a write.|
|Second retirement|Word 04e8 adds freshly injected C to b with signed clipping. F and b remain intact. Both instructions target phase, tag zero, one local iteration, one global step. The final pair leaves C equal to the ordered masked-parent aggregate. A further complete pair preserves these lanes. Timer, program cursor and session history need not be fixed points.|
|Controller|B writes register 29 with 04010003 hex, weights 7–10 and zeros at 11 and 13. P stores two words out of 512. Y uses one of 16 descriptors, offset zero, length two, positive 16-bit repeat. L accepts a nonzero tile count then address and four big-endian words. Q reads addressed tuples. See [P1 controller](../../hardware/rtl/io/tcfp_cmd_interface.v) lines 655–669, 1070–1129 and 1153 onward, and [C controller](../../TCFP-H05/C/profiles/H05-C/rtl/tcfp_cmd_interface.v).|
|Host|Authoritative input versions, configuration identity, prior full read and host version number. Payload for the prior grid is 784 or 64 bytes plus 196 or 16 bytes per separate bias vector. The old bias can instead be viewed in the shadow. Fields, shared taps, ranks and depth tables cost O(n²) more. Python container overhead is excluded. No hardware coherence, cryptographic identity or persistent epoch is assumed.|

All changes occur after completion, with fixed program memory and stable mode through each launch. Neither deferred host writes during busy nor interrupted loads are admitted. The [byte bench](../../algorithms/spatial/reuse/stream.sv) overrides RX data, valid and TX busy on the simulated top. It never writes DUT tile storage. It checks actual controller loads, decoded issues, step starts, masks and full four-lane grids. H05-C uses the existing simulation clock bypass. No physical port, board or startup test occurred.

## Representation and repair

Let S clamp to signed 32 bits. Each surviving parent j contributes S(floor(pⱼFⱼ/65536)). Accumulate these terms with S after each add in N,S,E,W order, giving Gᵢ(p). Only unit north and optional unit west are used. For fixed fields and weights the A01 map is Tᵦ(p)ᵢ = S(Gᵢ(p)+bᵢ). Let v be its rank-ordered evaluation. Rep requires **(v,F,G(v),b)** at every site, with a compatible idle controller. Old C before the final sample is insufficient. The full A01 horizon establishes Rep because every live parent of a site was settled before its last update. [Thirty-six stored A01 terminal hashes](crosscheck.txt) matched fresh Rep and survived one more modeled pair.

An edit changes b to b′. Mark edited vertices with height 1, others 0. Visit in increasing rank. An active parent of positive height h raises the child height to at least h+1. H is the maximum. A zero-height site has unchanged bias and no affected parent. Induction on rank shows that both phase and C stay valid there. After t full pairs, all sites of height at most t are valid. At the next pair, each needed parent is already correct. This argument uses exact word operations, including successive saturation, and makes no linearity assumption.

The host seed uses S(old C + b′) rather than a delta. Since unchanged sites already satisfy the old equation, the edited grid exactly represents the first synchronous update from the old solution, **even for simultaneous neighboring edits**. The coupling after that step is still G(old v). The remaining horizon is max(0,H−1). An endpoint-only edit can therefore avoid all native commands by doing the new local arithmetic on the host. The unseeded policy isolates state reuse without host output arithmetic. Its H may equal the full horizon.

The condition is selective forgetting. Old phases outside the forward closure remain useful. Arbitrary obsolete phases inside the closure wash out in H pairs, with correct fields and new biases. This statement concerns pair boundaries. Intermediate masks may temporarily zero correct terminal phases. A structural path predicts possible influence. Actual differences are compared lane by lane against the preceding version. Changing a field, global weight, program, mode or topology invalidates this graph. Use the registered target and reload from authoritative data, or reject an unsupported target. Never assume an unseen external mutation can be detected from a host shadow.

## Prefix stream · digital measurements

The three schedules have identical bias sequences, output obligations and full-grid query frequency. Each starts with one complete setup and includes one deliberately stale version requiring reload. The resident full reference also gets sparse input edits and program reuse. It runs the best two-word A01 full horizon, without relying on prior phases for correctness. An independent fresh evaluation starts from zero for every version. Reloading all inputs every time is priced separately.

|Profile and versions|Policy|Commands|Fabric clocks|Tile receipts|RX / TX bytes|Packets|
|---|---|---:|---:|---:|---:|---:|
|P1 · 26|Full|364|8,814|17,836|5,243 / 20,543|81|
||Propagation|254|6,123|12,446|5,232 / 20,539|80|
||Seeded|208|5,004|10,192|5,210 / 20,531|78|
|H05-C · 17|Full|68|1,547|272|927 / 1,193|54|
||Propagation|48|1,080|192|916 / 1,189|53|
||Seeded|20|446|80|828 / 1,157|45|

The seeded window totals fell **43.2%** and **71.2%** respectively on these specific streams. The latter includes nine zero-launch versions on a very short path. P1 has three. A null-aware full comparator would subtract 339 or 91 clocks and 15 bytes once. All policies loaded 205 P1 tiles or 30 H05-C tiles including initialization and fallback. Every native retirement produced a complete participant mask, regardless of logical change. Multiply receipts by four for lane assignments, with full-tile host loads accounted separately. They are not useful arithmetic-operation counts.

![Seven-site timing, closure size, native receipts and stream totals](prefix7.svg)

![Two-site timing, closure size, native receipts and stream totals](prefix2.svg)

### Crossover and amortization

For R positive pairs, count 41R+g(2R−1) clocks from first issue to last done, with g=4 on P1 and 3 on C. A skipped launch has no such window. Each saved interior pair saves 49 or 47 clocks. For one edit at zero-based row r the plain horizon is n−r and seeded horizon n−r−1. Sparse does not imply short. An early edit and a dense update can each need six seeded rounds on seven. The terminal edit saves the most. A conservative fallback runs L rounds and reloads everything.

With m=n² and e edited tiles, a full Q costs 3+17m combined bytes. L costs 3+17e if e>0. Each nonempty Y costs 15, and B plus P cost 50 on initialization and fallback. An all-tile fresh reload with resident program except the same two staging events would transfer **43,962 / 2,769** bytes for the respective streams. Sparse residency alone cuts that to 25,786 / 2,120. Shortening a nonempty launch saves no wire bytes. Only eliminating Y yields the further 45 / 135 bytes. With dense edits L costs as much as reloading the grid.

For a serialized model add each version’s host time, wire bytes times ten divided by baud, and issue-window clocks times period. This excludes unmeasured parser, driver and scheduling delay and assumes no overlap. P1 at its 11.765 ns design constraint converts 8,814 to 103.70 μs and 5,004 to 58.87 μs total. C at nominal 50 MHz converts 1,547 to 30.94 μs and 446 to 8.92 μs. At 115200 baud 8N1 the C streams cost 184.03 and 172.31 ms on the wire alone. P1 has no physical UART measurement. For equal wire costs, one interior pair only pays for an extra 0.576 μs of P1 or 0.94 μs of C host work. Comparing different serial time and host costs requires the whole sum.

[Host samples](host.jsonl) used CPython 3.14.4 on an i7-11700, unpinned, nine batches of 30 complete streams after warm-up, perf_counter_ns, median per stream. Host planning includes change detection, full previous-state validation, layout and depth computation, packet construction, a final validation, and access to predecoded shadows. It excludes actual I/O, deserialization, shadow allocation and the optional delta diagnostic. These are software costs of this implementation. Even the full comparator incurs the conservative cache audit. A simpler full-only planner could bypass it.

|Median μs per complete prefix stream|Serial fresh phases|Incremental CPU suffix|Full planner|Plain planner|Seeded planner|
|---|---:|---:|---:|---:|---:|
|P1 inputs|96.48|91.54|4,556.71|4,639.46|4,247.22|
|C inputs|7.98|12.34|542.46|507.97|575.57|

The CPU references return all phases in memory and omit hardware scratch and transport. The suffix reference scans changes and stops once past the last edit with equal outgoing phase. Full validity checking is itself O(m) and can cost more than simply computing all answers. Small differences between planner samples are noisy. No end-to-end acceleration claim is supported.

## Other families and failure observations

- **Segments.** Fourteen paths on seven, maximum length four. Two independent updates cost 45 then 94 seeded clocks separately versus 94 together with the same final hash. Combining equal-depth work shares global issue. The two-site split has only singletons.
- **Cone.** A rank-zero edit reaches 28 of 49 sites, with 588 global tile receipts after host seeding. Later ranks reach 21,15,10,6,3,1. Parent contributions accumulate with path multiplicity and clipping. The overlap case reached 28 sites but changed 26 phases. This is still not a rectangular aggregate.
- **Boolean.** Bias is zero or INT_MAX. Saturated addition realizes OR. Adding an already covered second source produced no changed P1 phase despite 21 structurally reachable sites. Deleting the first changed seven phases, removing the last cleared the cone. A monotone insert-only shortcut would leave stale truths. Rank reevaluation handles deletion.
- **Signed.** The rotated field alternates half and minus unity on surviving edges. For a half tap, input 1 plus delta 1 yields 1, whereas separately flooring the two products gives 0. Nonlinear and tagged modes are excluded. A half contraction alone still fixes raw −1 and 0.
- **Clipping.** With M=INT_MAX, (M,1,−1) and (M,0,−1) both end at M−1. Blindly subtracting one yields M−2. The lower-bound case mirrors this. Both hardware-stream edits produced zero changed phases inside a six-site structural closure. A replacement difference can be 4,294,967,295. The diagnostic integer certificate requires old and new partial sums, each edit delta and every cumulative delta to fit. It accepted 17/25 and 12/16 prefix transitions. It recomputes prefixes on the host and is never required by either exact repair.
- **Stale scratch.** A correct phase with terminal C corrupted from zero to one would seed bias seven as eight. The explicit algebra check forced reload. [Fault tests](audit.json) include corrupt lanes, mask, weights, identity and version, plus rejection of unsupported domains. A host cannot infer an unreported board change. The simulated stream assumes sole control and matching configuration.

See the [proof ledger](gates.md) for exact domains, [programs](../../algorithms/spatial/reuse/README.md) for reproduction and [follow-on proposal](next.md) for engineering priorities.
