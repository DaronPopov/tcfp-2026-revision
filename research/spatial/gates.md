# A01-ALG · qualification ledger

Run A01-20261222 on the local Linux worktree rooted at R02 a1a579b1706ea24da77a3a01c4d69e9df93b2bc7. [File hashes](../../manifests/spatial.sha256) bind the source and results. The seal excludes itself. Use Bash, Python 3.14.4, g++ 15.2.0 with C++20 -O1, Icarus 12.0, Z3 4.13.3, Lean 4.19.0 with the original package lock and LuaHBTeX 1.22.0. One simulation at a time with 90 s compile and 240 s execution limits. Two 15 s Z3 checks per unit layout and side. No physical access.

|Gate|Status|Basis and limits|
|---|---|---|
|G01|PASS|R02 2,106 regular hashes, 11 closures, R01 archive, NER audit, final H deliveries and R02 replay checked. H01 preload remains FAIL 108/112 per [authorized exception](../../R02-LEDGER.md).|
|G02|PASS|[Matrix](machine.md) bounds the admitted controller and numerical subset.|
|G03|PASS|[Traces](rtl.jsonl) include R01 packet fixtures and H02 fixtures replayed on H05-C, alias and mixed divider controls.|
|G04|PASS|[Dependency theory](README.md), rank induction and ordered clipping witnesses.|
|G05|PASS|[Portfolio](../../algorithms/spatial/cards.md) and [holdout](holdout.json). Integral sums, min paths and general half convergence excluded.|
|G06|PASS|Direct scan and diagonal path aggregation relative to the original registry. Finite-word and sampled digital scope only.|
|G07|PASS|[Nine checked facts](axioms.txt), [Lean source](../../formal/spatial/Spatial.lean), [two-run SMT](dependency.json). No proof of compiler or RTL translation.|
|G08|PASS|62 program runs, 517 retirements, complete lane comparisons, decoded issues, receipt masks, byte replies and cycle spans. Simulated top wrappers with RX and TX overrides.|
|G09|PASS|[30 templates](search.json), 81 training tuples, deterministic order. No unrestricted shortest-program claim.|
|G10|PASS|[Cost table](README.md) includes setup, readback, occupancy, independent grid counts and serial and parallel alternatives. No CPU or physical throughput comparison.|
|G11–G13|N/A|Organization work is a separate diff.|
|G14–G16|N/A|Final integration recorded in the organization ledger.|

The original 54 R01 names and 22 hardware names have no qualified-name intersection. The earlier 29 theorem types overlap R01 as recorded in [overlap.csv](../../formal/registry/overlap.csv). Counts describe inventories, not independent evidence. Hardware duplicates are collapsed by the R02 registry. The new proof uses standard axioms only. Initial development exposed an unavailable contradiction tactic and a remaining zero-add goal. Explicit Classical.byContradiction and MAC.startZero discharged them before acceptance. An early dependency build reached the copy step before the extension existed. The complete build and audit were rerun from scratch. Negative algorithm witnesses remain part of the checked records.
