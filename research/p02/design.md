# Timing diagnosis and transaction invariant

## B0 · immutable control

At discovery both the private main ref and local research/p01 pointed at 260700d2872b9b695757ce855c440fea7ee549a0. All requested anchors occur in its ancestry. The historical classification remains 19 pass, two timing failures and one blocked competition gate. We verified the P01 RTL seal and SHA-256 of both original routed checkpoints, netlists and reports, then opened the DCPs read-only in new Vivado working directories. No fresh legacy placement is implied. [Small path inventory](old2/paths.csv) · [Large inventory](old7/paths.csv). Each reports multiple endpoints per class with launch, capture, slack, levels, delay, uncertainty and skew where available. Full P01 global paths remain in [A2](../p01/route2/timing.rpt) and [A7](../p01/route7/timing.rpt).

|P01 path|Evidence and cause|Remedy tested|
|---|---|---|
|Both input hold −0.502 ns|values[0] or values[18] to bias D, same-edge 0 ns earliest launch, no data logic, capture clock arrives 0.973 ns later in the OOC model. On side two data delay is 0.924 ns before the hold check and uncertainty. No implemented upstream register in this path.|Place an ingress bank in the design and require a falling-edge client contract on its outer side. Period relaxation alone cannot repair same-edge skew.|
|A7 rule to meta −5.013 ns|The debug output sees the same signed change and pending logic as the functional fanout. 14.770 ns data including 8.679 ns route, plus output requirement.|Register probes and snapshot.|
|A7 rule to pending −2.542 ns|14.300 ns through 30 levels including 21 CARRY4 and 8.209 ns route. Next two pending slacks −2.233 and −2.163. Change detection feeds both write CE and successor pending. Phase register paths also fail at −1.967.|Cut after each ordered clip. Compare from a register.|
|A7 operand validation and clear|Input setup down to −3.252 ns. Bias CE −1.207 ns includes 11.700 ns routing. Epoch register +0.341 ns. Run and response registers have over 2.9 ns slack.|Capture one coherent request. Keep clear global and remeasure after route.|
|A2 internal|Worst internal setup +6.557 ns. No justification for paying two more cycles per hop on the small part if B1 closes.|Keep boundary-only candidate.|

## B1 and B2 timing boundary

```
falling-edge peer launch     external contract only
           ↓
rising ingress bank → validate / apply → local work → certified idle
                                                        ↓
peer samples on falling edge ← registered response and full snapshot
                                                        ↓
                                        take on rising edge → free
```

The producer is a real register bank that holds 34n²+12 request bits and launch control. The consumer bank captures 32n² phase bits and status. Neither is a host transport. A single rising-edge clock drives every implemented register. The external client has to deliver data 0 to 1 ns after the falling edge and capture outputs with 1 ns setup and zero hold at a falling edge. This reserves half a period for each interface path and models an opposite-edge synchronous peer, including synchronous reset. The peer is an integration requirement, not an observed board property. TIMING-18 flags the missing other edge. No rising-edge transfer is authorized at these outer ports. Check both path polarities and the no/partial delay and unconstrained endpoint sections before accepting this scope. HD.CLK_SRC and boundary part-pin locations remain unspecified in OOC mode. The CFGBVS warning belongs to future I/O integration. No timing exceptions, false paths, multicycle assumptions or disabled functional checks were added.

For a depth h recorded by the independent P01 graph model, an update including init costs h+2 clocks in B0, h+4 in B1 and 3h+4 in B2. The two common inner clocks are application and the empty decision. P02 adds ingress and immutable response capture. Add one rising edge per take and all observed additional stalls. From an empty interface to the next acceptance the immediate-take interval is the same busy+1. A query or rejection bypasses propagation. Reset dominates all transfers. The extra reset recovery edge precedes the timed session. No overlapping external epochs or responses. Eight-bit epoch wraps are session-local, ticks fit comfortably even for the longest ring return. Snapshot changes only on successful capture, rejection status capture or reset. The phase vector is a result only when response, configured and no error agree.

## Local causality

At admission the rule, biases and enabled sender edges are fixed until drain. The tile at rank (row+column) mod n receives north and west unless the sender is cut. Outgoing edges from the last rank are forbidden. Only north participates on the Boolean column ring. The two distinct inputs on side two are never multiplied by opposite-direction aliases. Updates seed changed biases and receivers of changed gates. A cyclic deletion clears every phase and seeds the remaining roots. Unsupported ring edge edits are rejected.

|Work edge|State sampled|Obligation after edge|
|---|---|---|
|1|Pending site samples registered enabled predecessors|v1 owns clipped north plus west|
|2|v1 uses stable bias|v2 owns second clipped sum|
|3|v2 compares against unchanged phase|Changed phases write and enabled changes mark successors|

No tile samples another tile's combinational result. Delivery is always accepted into pending. The architecture has no delayed packet channels. All initial work is born on the same edit edge. By induction all valid sites of a cohort advance in the same stage and new pending bits can arise only on the third edge. No controller issues a round or waits for other sites to advance. Idle sites have no arithmetic buffer or application enables. The one-cycle Boolean and signed equations are preserved at cohort boundaries. In particular a predecessor cannot change twice during an in-flight sample in this machine. A future heterogeneous pipeline would break this argument. The simultaneous pending/arrival mutation escaped under this invariant. The baseline P01 mutation does not have that protection.

Let F be the P01 local equations. For every admitted history, outside the current obligations each site already satisfies its equation. The first clip and second clip use the same signed extension and order as P01, with no fractional product. The induction begins on zero init, and an edit seeds every potentially invalid equation. For any one cohort, published values agree with F on the prior state. If a previously satisfied equation becomes invalid, an enabled predecessor changed and delivered its notification. Thus obligations cover the next inconsistent sites. The empty test includes pending, v1 and v2. No new work can arise during the empty edge because ingress is closed. An error is never an answer. A reset cancels the session and clears valid bits, so uninitialized or obsolete data registers cannot authorize writes.

On ranked graphs, induction over levels gives at most n productive cohorts even under ordered signed saturation. A ring insertion grows from the previous least solution. After deletion the clear starts at the bottom, so every true has an active witness. All columns are settled within n rounds, with at most one further unchanged return evaluation. The watchdog therefore permits 3(n+1) work edges. Termination of accepted work requires a running clock, and the next admission requires eventual take. Earlier transient arithmetic is outside the observation contract. No analogous guarantee applies to additive deltas or general fixed points.

[Lean refinement](../../formal/p02/PipelineStep.lean) proves masked publication given the arithmetic premise, propagation of the frontier invariant under reliable notifications, and empty-state soundness. Dependency audit in [axioms](axioms.txt). Concrete algebra is checked in unit and transaction tests. [Circuit harness](../../formal/p02/check.sv) checks 38 steps, t=0 reset, t=2 init, t=7 and 23 arbitrary ring replacements, stalled first reply and final readiness at t=37. It requires acceptance readiness and response success by fixed upper bounds and checks any earlier response, epoch and all four words. SAT trusts Yosys and the solver, without a separately validated certificate. Reachability witnesses come from simulation. No whole-network inductive RTL proof or universal synthesis equivalence.
