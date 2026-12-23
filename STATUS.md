# Current evidence · G01

**G01 · Logical geometry.** All 20 integrated out-of-context builds closed. The eight-port pair passed the modeled total-energy screen on cyclic loss only. Complete latency missed the 20% target and early stopping remained preferable. [Decision](research/g01/README.md) · [Qualification](research/g01/gates.md)

**P04 · Modeled energy.** Both 10% objectives failed. [Qualification](research/p04/gates.md)

**P03 · Digital integration.** Threshold and interlock pipelines closed on both parts. The early-stop stencil won on changing 7×7 streams. [Evidence](research/p03/gates.md)

**P02 · Digital only.** Both registered cores closed under a synchronous peer contract. The 7×7 route has 22 ps setup margin. [Qualification](research/p02/gates.md)

**P01 · Experimental only.** Local event semantics passed sampled RTL and routed functional replay. Timing closure failed on both parts. [Evidence](research/p01/gates.md)

**A08 · Dynamic propagation.** Both profiles passed sampled digital replay across 384 versions. P01 stays deferred. [Decision](research/dynamic/README.md) · [Scope](research/dynamic/gates.md)

**A07 · Pre-resident computation.** Both profiles passed digital trajectory, offset and delay tests. Even free transport leaves the measured CPU ahead. P01 is deferred. [Results](research/bounds/README.md) · [Gates](research/bounds/gates.md)

**A06 · Resident moments.** A single load yields exact signed sums and energies for bounded sensor windows. Later calibration queries need only the summary. CPU construction remains cheaper. [Results](research/moments/README.md) · [Gates](research/moments/gates.md)

**A05 · Channel screening.** Signed sample blocks yielded safe pair-selection bounds. CPU screening was cheaper than offloading. The device computes features, the host constructs independent tasks. [Results](research/features/README.md) · [Gates](research/features/gates.md)

## A04 results

**A04 · Resident pipelines.** Double integration and two-hop detail ran on both frozen digital profiles. A single warm exchange sufficed for each final grid. The standalone CPU routines remained faster. [Comparison](research/resident/README.md) · [Gates](research/resident/gates.md)

## A03 results

**A03 · Full observation.** The 7×7 seeded stream takes 52 instead of 78 exchanges with the same 5,004 simulated clocks. CPU suffix repair remains cheaper for this standalone problem. [Costs and scope](research/movement/README.md)

## A02 results

**A02 · Digital reuse.** On 26 versions of a 7×7 prefix, retained phases reduced execution from 8,814 to 6,123 clocks. Seeding edited phases on the host reduced it to 5,004. Full readback still dominates modeled traffic. [Results](research/reuse/README.md) · [Qualification](research/reuse/gates.md)

## A01 controls

**Qualified at the mathematical and sampled digital boundaries.** The direct prefix takes 339 simulated clocks on A200T-P1 and 91 on H05-C versus 507 and 137 for the historical triple. Four rounds suffice for the two-cut 7×7 scan. Diagonal propagation counts paths, with a Boolean specialization for reachability. [Performance and failures](research/spatial/README.md) · [Qualification](verification/README.md)

Physical evidence still ends at H05. The 30 long repetitions per image evolved one grid per batch inside one replay. Configuration-byte origin and isolated single-reset measurement remain open. The following records retain their original scope.

# R02 qualification through H05

**Partial physical qualification.** The [continuation](TCFP-H05-resume/qualification/GATES.md) records 13 PASS and two BLOCKED. G04 leaves the origin of configuration traffic unresolved. G13 lacks an isolated single reset. G09 covers corrected reconnect behavior only. G14 supports the measured scheduling improvement on this corpus.

|Target|Supported result|Limit|
|---|---|---|
|A200T-P1|49-tile digital implementation|Board, complete post-synthesis serial and SDF qualification open|
|H01 and H02|Four-tile physical computation and on-chip cycle measurement|PCB revision unknown and epoch-zero rejection retained|
|H03 and H04|Digital schedule change, physical recovery and diagnostics|UART silence, unready status and excess cold bytes remain historical failures|
|H05-R|Bounded transport baseline|Initial reconnect failed before correction|
|H05-C|Physical optimization, 1,632 matched programs|One full replay per image, no independent clock calibration or full timing-corner sweep|

[Performance](R02.md) · [Historical evidence](hardware/profiles/README.md) · [Provenance exception](R02-LEDGER.md)

The following dashboard applies to the original A200T digital revision.

# Qualification dashboard

**R01 · qualified research consolidation and formal publications within the frozen digital scope.** All six documents are private drafts. See the [gate record](R01.md) and [claims ledger](manifests/claims.csv). Evidence labels apply to individual propositions.

|Boundary|What has evidence|What remains open|
|---|---|---|
|Lean|54 current audited theorems, standard axiom subsets. All 29 previous printed theorem types recur.|Arbitrary word dynamics, full controller and source translation|
|Digital command interface|Fixed 21-command column scan, symbolic phase and bias, 15,859 edges. Row and broadcast have separate output checks.|Other schedules, arbitrary stalls, serial pins|
|Simulation|1,052 differential cases and seven further families of 16 each. R01 compared retained events. Nine grid fixtures ran again.|Five further families have only sample evidence|
|A200T implementation|204,927 routed nets, internal setup +0.038 ns and hold +0.031 ns at 11.765 ns|Pin and I/O constraints, electrical and methodology findings|
|Netlist and board|Routed functional receive startup 42 07 hex only|Full post-synthesis serial timeout, both SDF elaboration timeouts, physical qualification|

The exact mathematical sum needs every intermediate prefix in range. Otherwise the result is the ordered clipped sum. Raw half multiplication fixes both −1 and zero. The historical convergence study improved the number of passing held cases but did not establish better worst-case performance.

**Tracked limitations** · Q-TIME and Q-BOARD remain blocked. Q-MAC barrier safety uses abstract responders. Q-PREFIX relies on graph lowering and the encoder. Q-OTHER retains the failed early issue-timing attempt separately from the accepted output proofs in results/extra.log under NER-06. The [roadmap](ROADMAP.md) keeps these issues separate from frozen RTL.
