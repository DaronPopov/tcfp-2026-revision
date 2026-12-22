# P03 v1 · external contract and architecture

## Application and boundary

A synthetic monitor has an n by n matrix of signed 8-bit readings. Mark a site when its reading is at least 10. An exposure at a source propagates along a directed dependency edge. The downstream controller needs the complete map of exposed sites and a column interlock when **every** site in that column is exposed. These interlocks are computed from completed engine phases, not from samples. The fixed threshold is a benchmark choice with no safety interpretation. No assumptions about a physical sensor or actuator.

For row-major site i, north is (i−n) mod n², west is the prior column with row wrap. Ranked senders forward south and east except when (row+column) mod n equals n−1. A ring sender forwards only south. Thus opposite ports on side two would alias, but opposite directions are never summed here. The terminal rank wraps around the grid. Ranked depth is at most n sites. Ring columns are independent strongly connected components of n sites each.

Let b be the threshold vector and F(x) the componentwise OR of b and enabled predecessor bits in x. Ref returns exactly those vertices reached from b by a path of length ≥0, and a column-wise AND of this vector. In ring mode this is equivalent to a column OR of b repeated down the column. In ranked mode the independent search needs no arithmetic ordering. The required unit of work is one accepted sample frame, followed by exactly one versioned map and interlock. Even unchanged samples consume service. Raw history is unnecessary after completion. Every algorithm sees identical full signed inputs in the live tests.

## Wiring

```text
signed frame → threshold and XOR with previous → slot → local dependencies
                      ↑                                      ↓
               accepted bitmap ← success             committed phases
                                                             ↓
client take ← held bitmap, trip and status ← bit extraction and column AND
```

The [live module](../../hardware/p03/live.sv) implements producer and consumer logic in one synchronous top. Threshold, delta and slot capture share an edge. Column reduction and snapshot share another. The producer stores the accepted bitmap only on successful completion. Rejected inputs cannot alter this history. All ingress edits are batched absolute replacements. No additive event coalescing or host-prepared cones. The clocked engine receives frame, XOR mask, gates and expected epoch from registers. Engine completion precedes consumer capture. Debug probes are pipelined separately.

|Port bundle|Meaning|
|---|---|
|clk, rst|Single rising-edge logic. Synchronous active high reset. Hold across at least two rising edges and allow one release edge before driving valid. Reset cancels every slot, including an unconsumed reply. Never count a transfer while reset is asserted.|
|valid, ready|One transfer on their conjunction at the sampling edge. Hold payload and valid until accepted. One reserved slot from put through take. No enqueue on take.|
|samples, ring, init_req, expected|Site i occupies bits 8i through 8i+7, two's complement. Init selects topology, ignores samples and expected, clears history and returns version zero. Otherwise ring must match the session and expected is the previous eight-bit epoch. Every bit pattern of the samples is legal.|
|response, take|Hold snapshot until both are high at a rising edge. Earlier take has no effect. Ready rises again after this edge. End of stream is the last required take. No autonomous packet boundary guessing.|
|exposed, trip|Site bits in row-major order, column j at bit j. Only consume on success.|
|epoch, ticks, configured, cleared, error|Eight-bit version increments modulo 256 including no-ops. Eight-bit busy count includes both interface banks. Clear indicates ring rebuild. A protocol error produces an error response. A watchdog failure invalidates configuration and requires init.|
|delta, pending, move, notify, meta|Registered debug masks. Included in the implementation resource totals. Outside the application payload. Delta belongs to the accepted request. Other masks report prior engine edge activity.|

Reset synchronously clears the outer slot, registers release_q and resets the engine on its following edge. The outer reset has priority over response. An in-progress transaction can change now-hidden internal state on assertion but the delayed reset erases it before participation. Unreset payload registers have no live owner until admission. A sender must not replay tags from an earlier session. Epoch equality alone cannot detect a replay delayed through 256 successes. There are no independent link queues. A stalled downstream client can halt progress indefinitely without losing results. On malformed requests downstream must inspect error before data.

## Transport and variants

The [replay shell](../../hardware/p03/shell.sv) has a one-entry registered FIFO with no simultaneous replacement and a distinct response bank. It carries the P02 logical fields, including 32-bit words, per-site selection and sender flags, 2-bit mode, init, query and expected epoch. Full signed A08 replay uses this path. It rejects reserved mode, mixed init/query, stale updates, unconfigured use, noncanonical Boolean words and invalid enabled senders. There is no binary tile address to misdecode. The [Boolean replay specialization](../../hardware/p03/binary.sv) losslessly represents each admitted word by one bit on its outer bus. All sites at all required versions are observed. Every represented word is checked against actual P01 vectors before encoding. This is a separate compiled interface from live P03. Signed replay is RTL-only.

|Build|Behavior|
|---|---|
|V0|P03 producer and sink with pinned P02 B1 on side two, B2 on seven. Control RTL only in this harness.|
|V1 mixed|One hop per enabled Boolean evaluation. Signed work keeps both ordered clips and comparison. Epoch, sender masks and observation from P02.|
|event|V1 live with Boolean mode guaranteed by wiring. Unused arithmetic can be removed by synthesis.|
|sweep|Identical live wrapper. Nonempty changes evaluate every site synchronously for n rounds. Skip entirely unchanged frames at ingress.|
|early|Same dense control with global early stop when no changed sender can affect successors. The final sweep doubles as a completion check.|
|binary|V1 replay specialization for both Boolean families including sender cuts.|
|F0|Original mixed P02 comparator in its own P02 aperture. Independent of the new live comparison.|

The FIX synthesis switch is legal only for live Boolean builds. N is 2, 7 or 8 for new RTL. Never set LIVE or BINARY on an arbitrary signed client. No asynchronous ports, generated clocks, packet fabric, physical IO standard or power policy.
