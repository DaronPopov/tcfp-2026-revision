# A02 qualification · 2026-12-22

**Qualified spatial state reuse and digital incremental improvement** for the sampled resident streams, measured from issue to retirement. Host arithmetic, validation and transfers are separate. No end-to-end or physical speedup established. Use the [study design](protocol.md), [tool versions](../../algorithms/spatial/reuse/README.md) and [change manifest](../../manifests/reuse.sha256) to identify this run. The manifest excludes itself. The enclosing Git commit identifies the reviewed tree.

## Proof boundary

[Lean source](../../formal/reuse/Repair.lean) imports A01. The [13 axiom reports](axioms.txt) use subsets of propext, Classical.choice and Quot.sound. The model assumes legal paired transitions, local dependence, a ranked graph and the indicated height budgets. Application to controller bytes relies on separate checks.

|Obligation|Evidence and limit|
|---|---|
|T1 and T6|untouched and localEq give equality outside the dependency closure. A cut removes influence when the masked contribution is constant. Instantiation uses the planner graph. Commands remain global.|
|T2 and T3|settled and repair give the budget bound. [27 SMT checks](smt.jsonl) cover unit layouts at column zero on both sizes with arbitrary old biases and a replacement. Disagreement at the horizon was UNSAT. A zero-to-one impulse witnesses one fewer round. Z3 results rely on the independent encoding and solver, without a checked proof certificate.|
|T4|exactFold, safeDelta and prefixDelta require range conditions. clipped refutes unconditional correction. The planner uses ordered saturation directly.|
|T5|stable, seeded and chain support repeated seeded edits. Reapply repair for unseeded edits. The invariant covers the modeled representation at completed boundaries.|
|T7|reload permits arbitrary incoming scratch in the recurrence. Rejection and certificate checks in Python have finite tests only. Silent external writes are outside the contract.|

## Gate results

|Gate|Status|Evidence and scope|
|---|---|---|
|G01|PASS|[Pinned ancestry and export checks](baseline.sh), 2,106 R02 entries and 11 profiles. [Digest pairs](integrity.txt) identify stdout from integrity.py and history.py before and after as ner and history with suffix -post. Historical H01 preload remains FAIL at 108/112 with only the [four prior exceptions](../../R02-LEDGER.md).|
|G02|PASS|[Lane and protocol table](README.md) and [byte bench](../../algorithms/spatial/reuse/stream.sv).|
|G03|PASS|A01 suite replayed 62 runs on both controllers. [Cross-check](crosscheck.txt) matched 36 terminal hashes.|
|G04|PASS|[Program contract](../../algorithms/spatial/reuse/README.md) and ranked selective forgetting in the report.|
|G05|PASS|T1–T6 within the assumptions above. No general lowering theorem.|
|G06|PASS|[Paired streams](paired.csv) include shorter unseeded and seeded schedules.|
|G07|PASS|Fresh topological oracle checked each version including forced reloads. See T5 and T7.|
|G08|PASS|[RTL records](rtl.jsonl) cover 227 version trials and 1,532 retirements across both sizes with zero unexplained disagreements.|
|G09|PASS|[Bounded audit](audit.json) covers 318 site and strategy combinations. Earliest matching repeat count on an impulse cannot establish ISA-wide optimality.|
|G10|PASS|Faults, signed floor, clipped edits, profile switches, aliased topology and short horizons in audit and cross-check records.|
|G11|PASS|[Cost analysis](README.md), paired rows and [host samples](host.jsonl). Wire bytes are modeled.|
|G12|PASS|[P01 proposals](next.md) tied to transfer and commit counts.|
|G13|PASS|Reader guides updated in place. Historical payloads retained without relocation.|
|G14|PASS|Fresh staged export reproduced RTL and Lean audit. A01 suite, proof and paper builds, frozen offline replay, TR-008 double build, local link and checksum checks passed on Linux. External caches required.|
|G15|PASS|Local research/a02 review only. Git parent is A01-ORG. No device actions or remote writes.|

Full RTL translation, A200T physical qualification, complete timing corners, PCB identity, startup-byte origin, isolated reset and missing H01 versions remain open.
