# Legal execution and evidence boundary

## Capability matrix

|Resource|A200T-P1|H05-C|
|---|---|---|
|Closure and target|[49 tiles](../../hardware/profiles/A200T-P1.json), digital Artix-7, 7×7 periodic|[4 tiles](../../hardware/profiles/H05-C.json), Basys 3 study, 2×2 periodic, simulated here|
|Neighbor snapshot|Old phases N,S,E,W with shared weights. For input at row r, north is r−1 modulo n.|Same order. N=S and E=W as addresses. Four products still enter the MAC.|
|Continuation|[P1 controller](../../hardware/rtl/io/tcfp_cmd_interface.v) PR_DECODE and PR_WAIT. Four clocks between retirement and continuation issue in one descriptor.|[C controller](../../TCFP-H05/C/profiles/H05-C/rtl/tcfp_cmd_interface.v) optimized continuation, three clocks. Initial launch and final drain remain.|
|Configuration|B writes 29=04010003 hex, weights 7–10, zero at 11 and 13. Unit north or all quarter, full linear.|Same values. No in-program control-register write.|
|Program|P replaces loaded length from offset zero. Capacity 512 × 32 bits, up to 16 Y descriptors. Positive 16-bit repeat. Loaded interval bounds checked.|Same. Each descriptor sets tag, global-step ceiling, offset, length and repeat. No new input per repeat.|
|Data|L and Q positive byte count, nibble row and column, one four-word tuple per addressed tile. 784 grid bytes.|Same, 64 grid bytes. Only valid in-grid addresses admitted.|
|Completion|Y response 00010004 for tested tag zero and one step. Z combines a load list, one execution descriptor and readback of those addresses. B/P/L and Q header 06.|Same observed success frames. Error, timeout or ambiguity invalidates access. No live reconnect attempted.|

In both closures active coupling injects into lane 2 before each operation. Tile register order low to high is phase, field, coupling, bias. A command snapshots phases and reports tile receipts before the next command. Masking phase cuts an edge without suppressing a commit. The matched emulator is [model.cpp](../../software/emulator/src/model.cpp), especially Config::decode, injected and iteration. The [tile](../../hardware/rtl/core/tcfp_core_tile.v) and [core](../../hardware/rtl/core/tcfp_iterative_core.v) lines 410–438 implement the state and micro destination. All A04 commands are full signed Q16.16, one local iteration, one global step, tag zero, sine disabled. Fixed issue count, no data-dependent branch. Completion of a repeated program alone gives no convergence result.

Bits 2:0 opcode, 3 micro, 5:4 A, 7:6 B, 9:8 destination, 17:10 iteration count. Higher modulation bits are clear. The A01 encoder admits phase destinations. The [A04 mapper](../../algorithms/spatial/resident/pipeline.py) additionally checks the actual destination bits for exactly one bias write. Coupling is transient. No memory beyond these four words is assumed.

|Word|Meaning|Last use|
|---|---|---|
|044A|phase ← clipped floor(phase × field / 65536)|Mask terminal row to zero for the next snapshot. Field is 65536 elsewhere.|
|04E8|phase ← clip(coupling + bias)|Normal recurrence step.|
|07E8|bias ← clip(coupling + bias)|Last velocity add consumes acceleration. Prior masked phase survives.|
|042B|phase ← coupling|The first filtered field overwrites the initial phase.|
|04B9|phase ← clip(bias − coupling)|Second background is sampled directly and the original remains in bias.|

### Lane diagram and time order

~~~text
Integration       phase                 field       coupling                bias
load              x                     cut         0                       x
n−2 pairs         partial velocity      cut         prior masked north      x
044A              masked phase          cut         scratch                 x
07E8              masked phase          cut         masked north            velocity
n−1 pairs         position              cut         preceding position      velocity

Detail            phase                 field       coupling                bias
load              x                     0           0                       x
042B              B(x)                  0           B(x)                    x
04B9              clip(x−B(B(x)))       0           B(B(x))                 x
~~~

The integration program stores [044A,04E8,044A,07E8]. The first descriptor executes offset 0 length 2 repeated n−2 times when positive. Offset 2 length 2 executes once. That is the velocity seam. Offset 0 length 2 executes n−1 times. Detail uses two single-word descriptors. Staged dispatch splits at the seam. Batch puts all descriptors in one Y. Flat puts the chronological expansion in P with a single Z repeat. See [frames and event hashes](rtl.jsonl). Warm traffic skips B and P only for the same ordered session key. Every new job loads every tile. Repeat is never used as an input queue.

## Composition arguments

Let S clamp to signed 32 bits. The effective pass is p′₀=b₀, p′ᵢ=S(pᵢ₋₁+bᵢ). Coupling first samples the previous command's masked phase. After k pairs all rows through k are correct if row zero began correct. Induct on k using the strict predecessor rank. Hence any other initial phase is forgotten after n−1 pairs. The velocity deposit targets bias and leaves masked phase unchanged. Multiplication by unity preserves row zero, which still equals the new boundary velocity. Applying the pass lemma again gives every position. No stale non-source phase is needed. Row zero's velocity and all new biases are essential. Conditional integer equivalence follows by induction if every velocity and position addition stays in range. Clipping in the first pass must be retained in the second.

For B, every floor tap lies in [−536870912,536870911]. Four taps sum without overflow, even on aliased axes. Do not combine raw neighbors before flooring. The original input survives independently of the updated phase. The second coupling is the background itself. Final subtraction is signed saturating. The [Lean module](../../formal/composition/Pipeline.lean) proves initialized ranked settling, the two-pass handoff under the stated mask premise, quarter flooring, a conditional residual projection and a clipped non-associativity witness. The mask-to-graph lowering, exact ports, arithmetic units and program decoding depend on source inspection and sampled checks. The projection lemma assumes the first sweep and retained input. It does not certify the MAC. Z3 independently checked that no ordered partial sum of four arbitrary signed floor-quarters overflows, using 35-bit widened addition. The solver result is trusted without an independently checked certificate.

## Assurance matrix

|Observation|Fresh evidence|Detectable at boundary|Remaining limits|
|---|---|---|---|
|Final applications|One complete final tuple per tile, status per launch|Missing or malformed frames, visible retained-field errors and detail bias mismatch|An incorrect phase with valid framing may pass. A transient overwritten before readout can be invisible.|
|Checkpoint|Also a complete seam grid before launch two|Earlier opportunity for failure detection. The offline oracle checks the seam projection.|Adds one Q, 836 or 71 bytes. Content validation in the live application would require an extra independent check.|
|A03 stream|All four lanes after every input version|Local prefix equations establish the previous prefix representation under its session contract.|That validator does not cover the destroyed acceleration bias.|
|Offline audit|All issue snapshots, load records, step starts, commit masks and retirements, C++ and Python grids, separate serial specification and transmitted bytes|Observed mismatches at checked boundaries fail the run.|Unobserved transients, live serial timing, resets and translation outside tested cases remain open.|

Lease identity binds profile by side under the verified R02 closure, immutable application, route, weights, words and mode. Verification checks every ordered source digest before compilation. Retained state between independent jobs consists of program and configuration only. The host lease assumes sole, uninterrupted ownership. It cannot attest an actual image. On missing completion, interruption, unexpected command, power event, external reconfiguration or stale identity, stop and invalidate. A new verified idle session must reload B/P and the complete input. No blind retry. The bench bypasses physical RX and TX busy timing, waits by byte count and checks content after capture. Staged applications must gate the next send on success when implemented on real transports. No live transport is provided.
