# A01-ORG and integration · local review

Run A01-20261222 on Linux. Frozen R02 is a1a579b1706ea24da77a3a01c4d69e9df93b2bc7. [A01-ALG](../spatial/gates.md) is local commit 13f0b99487bfe459ebe43c913b710979acfe52f7. A01-ORG is the following documentation and inventory commit. The [navigation seal](../../manifests/navigation.sha256) covers the organization diff except itself. Exact revisions are recorded outside the commits they identify.

|Gate|Status|Evidence and boundary|
|---|---|---|
|G01|PASS|Pre/post R02 and R01 exports, regenerated profile catalogs, NER checks and all 63 passing hardware audit lines reproduced. [H01 preload](../../R02-LEDGER.md) remains FAIL 108/112 with the same authorized exception.|
|G02–G10|N/A|Separate [algorithm gates](../spatial/gates.md) apply.|
|G11|PASS|[R02 inventory](tree.csv), [literal references](references.csv), [path dependencies](locations.csv) and [retention proposal](README.md). No claim of resolving all dynamic paths.|
|G12|PASS|Reader guide, example, two diagrams and linked [evidence routes](../../verification/README.md). Relative destinations tested offline with exact Linux case. Live GitHub rendering NOT RUN because this revision is local.|
|G13|N/A|No moves or removals authorized or performed. Retention identity checked for all R02 paths outside the nine active guides and metadata.|
|G14|PASS|Fresh algorithm export reproduced search, holdout, Z3, RTL, Lean extension and PDF bytes. Frozen R02 replay, reset bench, source manifests and old Lake build with hardware trust log matched. Artifacts require the declared local dependencies.|
|G15|PASS|[TR-007](../../docs/pdf/TR-007.pdf), [registry](../../algorithms/spatial/registry.csv), [proof log](../spatial/axioms.txt), seals and limitation records. Original publications retained.|
|G16|PASS|Two local diffs, review of new paths and credential patterns, no inherited payload changes outside the allowlist. No new external code, public publication, device action or remote update.|

**Classification.** Qualified discovery at the rank-model and sampled digital scope. Qualified non-destructive navigation and inventory. Physical cleanup remains a proposal. No post-synthesis or SDF rerun, CPU timing, new board campaign, physical validation of A200T, or full RTL refinement. See [status](../../STATUS.md).

For exact checkout size and file count at either revision, use the Git tree rather than allocated blocks. Replace HEAD with the frozen hash for the baseline.

~~~bash
git ls-tree -rl HEAD | awk '{n++; b+=$4} END{print n,b}'
git diff --stat a1a579b 13f0b99
git diff --stat 13f0b99 HEAD
~~~

The private branch is proposed for review only. Check remote main against the frozen base again before any owner-approved publication. A local publication gate does not authorize an upload.
