# Retention decision · A01-ORG

**Keep the original paths.** This change simplifies navigation. It removes and relocates zero tracked files. R02 remains recoverable at a1a579b1706ea24da77a3a01c4d69e9df93b2bc7. The original main checkout and historical siblings are separate from the A01 worktree. The original checkout had no untracked or ignored scratch at inspection. None of the 2,108 exported worktree paths had multiple hard links.

## What was inventoried

[Path table](tree.csv) records every R02 file and symlink with logical length, SHA-256, Git blob, broad retention role, duplicate count including itself, incoming count, authority, action and recovery method. The link digest covers its target text. [Reference graph](references.csv) has 9,483 distinct source–target pairs from literal paths and the seal. [Pass-name references](locations.csv) also capture uses of directory names. [Generator](inventory.py) verifies every blob against a fresh Git export. To repeat in a clone with R02 history, run the following from the root.

~~~bash
d=$(mktemp -d)
python3 -B research/retention/inventory.py "$d"
for f in tree references locations; do cmp "$d/$f.csv" "research/retention/$f.csv"; done
~~~

Literal matches include comments, historical strings and self-contained paths within a delivery. Computed filenames, bare basenames and arbitrary external readers can escape this scan. A missing incoming edge never grants deletion authority. Classification is conservative. A historical delivery includes both source and results. For specific file provenance use the original component manifest alongside this table.

|Proposed move group|Entries|Files mentioning name|Reason to retain|
|---|---:|---:|---|
|H01|136|98|Later ordered closures use its iterative core. The preload gap must remain visible.|
|H02|145|131|Replay depends on the packet corpus and digital reference trace.|
|H03|209|55|Rejected R0 uses a reused named source slot and review Tcl remapping.|
|H04|359|74|R2 failed-source reconstruction uses D1 and the archived patch.|
|H05|341|55|The checkpoint supplies continuation images, formal modules and timing evidence.|
|H05-resume|99|15|The profile link, paired sessions and gates depend on sibling paths.|

The historical R01 and R02 reports and ledger stay at root. Their links and citation context are preserved. The active reader path goes through the [history index](../README.md). The original Lean packages import by module name, but package paths, source hashes, extraction tools, registries and the profile catalog have additional path dependencies. R02 replay reconstructs a sibling layout in temporary space. A directory move would require explicit old-path resolution and new portable checks, even with identical file contents. We chose navigation over that migration.

## Retention and proposed cleanup

|Class|Decision and retrieval|
|---|---|
|Source, contracts, third-party records|Keep. Recover by exact R02 path. Identity checks precede builds.|
|Fixtures and evaluation evidence|Keep historical cases, generation inputs and results. Refer to [migration map](../../manifests/migration-map.csv). New spatial seeds and commands live in the [algorithm record](../spatial/README.md).|
|Raw or unique evidence|Keep all captures, signoffs, timeouts, signed hashes, calibration records and authorization context. The 15 empty binary captures and ten empty lock placeholders are part of the delivery lists.|
|Historical documents and derived results|Keep original PDFs, executable reports, plots and source. No identical PDF or SVG pairs were found. Both H05 formal README paths have distinct context despite identical bytes.|
|Exact duplicates|Defer consolidation. H04-R2 and H05 full traces share 3,033,759 bytes. Two H03 event paths share 1,422,625 bytes. The checkpoint and continuation also share a warm capture and paired tables. Separate references are required for each seal.|
|Transient or uncertain|No unreferenced scratch, stale prompts or tool installations established as safe to remove. New simulation and proof directories stay outside the checkout. Preserve all unknown external material.|

**Safe future simplification.** Offer a documented sparse reader checkout with source and examples only, provided omitted replay dependencies are clearly listed. Test it in a new clone. Keep ordinary full checkouts for verification. This is a proposal only.

**Approval required.** Any tree move, deduplication, working-image cleanup or external archive action needs a per-path recovery drill, reference review and owner approval. No proposal to discard raw records. Git already shares identical blobs. Across 171 duplicate groups, the difference between logical path bytes and unique blob lengths is 8,564,193 bytes. This is neither reclaimable disk space nor a measurement of compressed history. A future removal from a checkout would leave prior Git objects reachable.

## Access and recovery

Before and after, the root has 28 entries, including six historical trees. README navigation drops from 43 Markdown destinations to nine links plus two illustrations. A runnable example now appears in the entry point. One click reaches proof, evidence, catalog, status and papers. R02 has 2,108 entries totaling 170,230,708 logical bytes. A01 has 2,151 entries totaling 171,612,244 logical bytes. See the [integration record](gates.md) for the counting method.

All ten [workstation roots](../archive/roots.json) existed during the audit. The six NER inventories and original cache paths remain external. See [original metadata](../../manifests/historical-index.json), [frozen file lists](../archive/freeze) and [path scan](../../manifests/paths.csv). The two local sibling links previously in CONTRIBUTING are now labeled paths. The six external milestone references formerly in the README are indexed by historical identity. No remote archive availability is assumed.

Recover only into fresh storage. The [baseline check](baseline.sh) exports R02 and R01 and revalidates both without touching main. For individual files use a full revision and the original path, then compare SHA-256 with tree.csv. The R02 seal covers 2,106 files, excluding itself and one symlink. The nine active guide or metadata replacements are README, REPRODUCE, ROADMAP, STATUS, CHANGELOG, CONTRIBUTING, CITATION.cff, algorithms/README and formal/registry/README. Their earlier bytes remain available from R02. No historical report or expected checksum was edited.
