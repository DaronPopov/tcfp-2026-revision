# A07 evidence ledger · 22 December 2026

**Scoped pre-resident computation and architectural characterization qualified. P01 deferred.** The positive performance hypothesis fails. Reported overhead elimination is counterfactual. These gates cover research evidence only.

[Replay commands](../../algorithms/spatial/bounds/README.md) · [Decision criteria](design.md) · [A07 checksums](../../manifests/bounds.sha256) · [TR-013](../../docs/pdf/TR-013.pdf)

|Gate|Status|Evidence and boundary|
|---|---|---|
|G01|PASS|[Inventory](protected.txt) and local branch research/a07 from verified published A06. Local main remained at R02. No changes to other branches.|
|G02|PASS|[Hardware table and contracts](README.md), both elaborated ordered closures, actual utilization reports and [resource review](decision.md).|
|G03|PASS|[A06 reconstruction](anchor.csv), earlier checks below and [H05-C long replay](long.txt). Archived 2.591 and fresh 2.620 clocks/block derive from construction only.|
|G04|PASS|[Contracts](design.md) frozen before sweeps. One legal initial load per trial, C first edits folded into that load. All subsequent writes and Qs retained.|
|G05|PASS|[Three workloads](README.md) including genuine producer/consumer and eight-step external event streams. No hypothetical injection credit.|
|G06|PASS|[Lean source](../../formal/bounds/Bounds.lean), [axiom audit](axioms.txt), [finite checks](limits.txt), [counterexamples](negative.txt). Proof scopes below.|
|G07|PASS|[Lowering](../../algorithms/spatial/bounds/work.py), exact guarded integer range, [bounded scheduler](../../algorithms/spatial/bounds/limits.py) and explicit rejected lengths. No ISA-wide minimum.|
|G08|PASS|[RTL](rtl.jsonl) and [checker](../../algorithms/spatial/bounds/replay.py). 456 groups, 768 retirements and 24,402 receipts across both sides before the extra historical batch. No unresolved mismatch.|
|G09|PASS|[Timing reconstruction](../../algorithms/spatial/bounds/modelcost.py), observed coupling strobe, sampled step, all tile masks, retirement and program edges. Historical and new issue windows kept separate.|
|G10|PASS|[Native comparison](../../algorithms/spatial/bounds/cpu.cpp), [fixed-shape constructor](../../algorithms/spatial/bounds/fast.cpp), [batches](native.csv) and [fresh run](repeat/native.csv). Hot throughput only.|
|G11|PASS|[All routes](cost.csv), [replay overhead](host.csv) and [session exclusions](README.md). No physical IO timing claim.|
|G12|PASS|[Limits](limits.txt), [serial sweep](sensitivity.csv), exact rational tests and service model. Conditional resources, no timing closure prediction.|
|G13|PASS|[P01 no-go dossier](decision.md). No approved performance mechanism, no design implementation.|
|G14|PASS|Fresh archived replay, prior proof builds, two independent byte-equal TR-013 builds, current local link checks, protected export and integrated hashes.|
|G15|PASS|Local-only handoff. [History](history.sh) checks original revisions. Historical exceptions remain. No remote or device action beyond read-only GitHub verification.|

## Revisions and preservation

The first 14 first-parent commits from A06 were checked in sequence. A06 b65d0d2d1eaaf0e9b9eb067a2c4ec05ee5bafab4, 75426c4, 1972e2a, A05 1f8af34, bf538ea, 2cc393d, A04 7128014, e62ca7f, A03 bf98d14, 9283382, A02 49b2cb3, A01 c5cc078 and 13f0b99, R02 a1a579b. Both origin/main and private main matched A06. Local main is intentionally 13 commits behind. No fetch or branch repair. The inventory excludes the sole directory symlink from regular-file hashing and verifies its target separately. The first naive checksum traversal rejected the directory, leaving no ambiguous file hash.

Design a6e45878f54bb1e590e4cb7790e836a7239a67c8. Trials and Lean 73aa25a3002cd3c2e83f30d0cb153d3b0878cb15. Final model and repeated timing dfa05f1aaabc38c0999519d64419b34f7eee3fc8. Obtain the enclosing documentation revision with git log -1 -- manifests/bounds.sha256. Only guide pages are updated in the original tree. The immutable inventory can be regenerated from the base tree and compared before and after. [Archive roots](../archive/roots.json) and [A06 evidence](../moments/gates.md) retain ownership and scope. External NER and H01–H05 stdout files matched byte for byte, before and after. All 2,106 R02 entries rechecked under their original semantics, 11 profile identities preserved. H01 preload remains FAIL at 108/112 under the [original exception](../../R02-LEDGER.md).

The fresh export replayed A01 direct 339/91 against 507/137, A02 full and repaired versions, A03 Z/Q validation, A04 split and resident controls, both A05 schedules and A06 fixture plus full emulator sweep. A05 [energy screen](../features/README.md) saved pair work only with retained raw data. Its 343→193 and 95→71 busy-clock observations apply to terminal energy. A06 337 clocks covers two observations per column. The [physical audit](../../results/r02/replay.txt) retains 1,632 paired executions, 63,646 retirements per image, 848 shorter windows. New H05 simulation used fixture 1043 with its original B/L/Q/P/Y/Q traffic. The independent H05 event digest includes 768 commands, 17,917 issue clocks and 17,921 busy clocks.

## Trust and exclusions

Resident.cone proves locality given a triangle inequality, reflexive distance and a radius-limited operation. Directed ring instantiation is finite enumeration. Resident.affine is exact integer algebra. Resident.serial assumes complete state equality through a split. It does not prove the controller. Resident.noCrossover uses additive integer time units. Resident.lossOfOrder checks the trajectory collision. Dependencies are standard propext, Quot.sound and Classical.choice as applicable in the inherited modules. No admitted theorem or new solver oracle. Existing symbolic checks replayed. New SMT NOT RUN. Native trajectory induction, encoding, lane survival, resource and service arguments remain analytic or sampled. The C++ oracle takes the expected committed grid at each event boundary. Only RTL checks actual continuity through legal writes. The independent ring and mathematical prefix check phases and intended observations. No claim of three independent implementations of the controller.

[Initial harness failures](probe.txt) retain the one-clock monitor error, rejected benchmark row order and scratch output collision. Exact request checks catch omitted events. Same-shaped stale frames can pass runtime validation. A raw oracle catches the dense stale case. No firmware epoch claim. Historical A03/A06 tests cover malformed and stale identities. No counter-wrap result beyond the short bounded windows, no live fault trials. GPU and multithreading NOT RUN for these small jobs. H06 N/A. Startup-byte origin, isolated reset, PCB revision, independent oscillator calibration, complete timing corners, physical A200T and full RTL translation remain open.
