# A04 qualification · private local review · 22 December 2026

**Qualified resident algorithms and scoped digital data-residency improvement.** The measured CPU wins. There is no projected application advantage against the native CPU and no new physical qualification. The result applies to the two fixed workloads, sampled controllers and matching final-output contracts. [Execution environment](../../algorithms/spatial/resident/README.md) · [Evidence hashes](../../manifests/resident.sha256) · [Report](README.md)

## Snapshot

Core research commit e62ca7f01b84b9ce89aa67d9ba0c73d133bcdf79. The enclosing documentation commit seals all changed files relative to A03 except the seal itself. At discovery the private main branch ended at A02. The following is the verified linear order, oldest first.

~~~text
R02         a1a579b1706ea24da77a3a01c4d69e9df93b2bc7
A01 ALG     13f0b99487bfe459ebe43c913b710979acfe52f7
A01 ORG     c5cc078b80452f02b82992c871fc71fb4d143616
A02         49b2cb3145b8a6f3d36d904d661e3a3545481e05
A03 runtime 9283382b274662e10e667b5672068ec76ff0edd7
A03 final   bf98d14f891c76e5089cfc04ea4c6229cbc280c1
~~~

## Gates

|Gate|Result|Evidence and boundary|
|---|---|---|
|G01|PASS|[Frozen exports](history.sh), R01/R02 and A01–A03 seals at their respective revisions. 2,106 R02 entries and 11 profile records. Historical H01 preload remains FAIL at 108/112 under the [four recorded exceptions](../../R02-LEDGER.md).|
|G02|PASS|[Profile matrix](machine.md), controller source, ordered-input hashes and actual packet replay.|
|G03|PASS|A01 search, holdout, SMT and 62 RTL controls matched. A02 replay regenerated 227 versions, 1,532 retirements, 65,168 receipts and paired costs. A03 replay matched 301 ledger rows, 86 RTL trials, failure controls and Lean audit. R02 acquisition replay and reset simulation matched.|
|G04|PASS|[Cards](cards.md) distinguish stages, output requirements, rejected and hybrid alternatives.|
|G05|PASS|[Five Lean statements](axioms.txt) and [SMT check](controls.txt) within explicit ranked and word-level assumptions. Axioms are subsets of propext, Classical.choice and Quot.sound. No native decision or admitted lemmas.|
|G06|PASS|[Mapper](../../algorithms/spatial/resident/pipeline.py) and both flat Z and batched Y resident schedules. No change to the processor.|
|G07|PASS|[48 traces](rtl.jsonl), 384 retirements, 15,576 receipts. Three distinct input grids per side per workload across four routes. Intermediate states matched word model and C++ emulator. Independent specification matched seam and final projections. No unresolved mismatch.|
|G08|PASS|[Failure tests](controls.txt) include omitted handoff, wrong direction and cut, lost bias, short horizon, ±1 rounding, stale incoming coupling, lease invalidation and 376 frame corruptions/truncations. Per workload 89 model cases on two (86 distinct, all ternary grids) and eight distinct on seven.|
|G09|PASS|[Observation matrix](machine.md). Explicitly tested that a well-framed wrong phase can escape the application parser. The lab oracle detects it.|
|G10|PASS|[Costs](cost.csv) cover complete requests and replies, descriptor windows, busy edges, receipts, logical work and storage.|
|G11|PASS|[CPU and host samples](timing.jsonl) and [fresh rerun](repeat.jsonl). Hot native arrays and separate checkpoint projections.|
|G12|PASS|[Application comparisons](README.md) and [seven](cost7.svg) and [two](cost2.svg) charts. Cold integration on seven is a counterexample to automatic transfer savings.|
|G13|PASS|A05, P01 and H06 options in the report. No RTL or device operations.|
|G14|PASS|Fresh Git export rebuilt simulation, controls, costs and proofs and reran CPU checks. Staged export verified relative links, change seal and double PDF build.|
|G15|PASS|Isolated research/a04 handoff only. No historical payload moves or remote publication. Git records the final documentation revision.|

## Further bounds

The impulse-only template search examined 12 and 147 candidate schedules on two and seven. Each found eight passing the probe. Cost here is enumerated candidate count. The shortest in this family uses direct bias destination and n−1 pairs per pass. Copy and omitted-copy alternatives were modeled only. The held random grids were used after selection. Search does not establish global optimality. Quarter overflow was UNSAT in Z3 4.13.3 with the exact query digest in the witness file. No proof certificate for RTL translation or solver correctness is claimed.

Historical external audit outputs matched before and after. SHA-256 of tools/reproduce/integrity.py stdout was 7dd2cb930ec815d3415785c949b1ce50b2990348ca4468a141f291aa8c96691a and tools/r02/history.py stdout was c936c3dcec7798648fcd5feeafbb8b895e5d5ac5603a09b27f8aa8a9684d4c14. The latter retained the sole prior GAP. The [R02 physical results](../../R02.md) concern 1,632 paired executions and 63,646 retirements per image. They do not measure this pass. Startup-byte source, isolated single reset, PCB revision, independent frequency calibration, full timing corners, A200T physical operation and the four historical preload versions remain open.
