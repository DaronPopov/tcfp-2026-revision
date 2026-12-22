# Qualification · A08

Pinned A07 and tracking main at discovery were 0dc6a3f06f1548ac92910b87a2410d0961bfec80. Local main remains on R02. The b65d0d2 lead is A06, already in ancestry. Design commit a6a169b17bd9967accf7c6285f8d9f7645508ebe precedes experiment 8939663104506ef4553b41e45b6b1dbfc64e512f. Documentation and the repeat are identified by the commit containing [the delivery seal](../../manifests/dynamic.sha256). Use git log -1 -- manifests/dynamic.sha256 to resolve it. [Commands and environment](../../algorithms/spatial/dynamic/README.md) · [Analysis and decision](README.md).

|Gate|Status|Checked scope|
|---|---|---|
|G01|PASS|Linked worktrees through A07, ancestry, private remote and isolated research/a08. [Baseline tree](protected.txt).|
|G02|PASS|[Historical exports](history.sh), original seals and 2,106 R02 entries. The H01 preload record remains FAIL at 108/112 under the existing four-version exception.|
|G03|PASS|[Ordered closure check and probes](../../algorithms/spatial/dynamic/replay.py), [lane model](../../algorithms/spatial/dynamic/work.py). Used forms and profile differences only.|
|G04|PASS|[Preregistration](design.md), [serialized inputs](streams.jsonl). Synthetic, shared prefixes, two observation schedules.|
|G05|PASS|Independent BFS and rank evaluation, C++ emulator, [native methods](../../algorithms/spatial/dynamic/bench.cpp). No general solver benchmark.|
|G06|PASS|[Paired removal](../../algorithms/spatial/dynamic/ablate.cpp) and [repeat](repeat/cost.csv). Robust ring finding on side seven. Signed dominance unestablished.|
|G07|PASS|A and C mapped, B consistency solver rejected, D previous control replayed. Host edits govern graph changes.|
|G08|PASS|[Five Lean statements](../../formal/dynamic/Dynamic.lean) and [axiom printout](axioms.txt). Standard propext, choice and quotient soundness only. Conditional dependency, repair and history hypotheses. No RTL translation.|
|G09|PASS|[Controls](controls.txt) and [failures](failures.txt). Solver trust for bounded ring formulas. Stale well-shaped output escapes parsing, independent reference detects it.|
|G10|PASS|[Digital traces](rtl.jsonl), 24 streams, 384 versions including repeats. H05-C 456 retirements and 1,824 receipts. A200T-P1 1,584 and 77,616. No unexplained mismatch in sampled coverage.|
|G11|PASS|[Version totals](events.csv), [independent byte calculation](../../algorithms/spatial/dynamic/detail.py), [span checks](../../algorithms/spatial/dynamic/analyze.py).|
|G12|PASS|[Matched budgets](cost.csv), [sensitivity](cost.svg). No crossover among measured streams. Session establishment and physical waits unknown.|
|G13|PASS|[Decision](README.md#decision). P01 deferred. No positive architecture qualification.|
|G14|PASS|Fresh experiment archive with independent timings, proof audit, RTL and model comparisons. [Double build](../../formal/dynamic/paper.sh), staged seal and link checks.|
|G15|PASS|Local delivery on isolated branch. Only current navigation edited among existing files. No hardware access or remote write. Verify with git status --short and git diff --diff-filter=MDR --name-only 0dc6a3f HEAD.|

## Earlier evidence

In a fresh A07 export, run the following from its root with the existing caches.

```bash
for f in verify reuse/reproduce features/verify moments/verify bounds/verify; do
  timeout 900 taskset -c 0-7,10 bash algorithms/spatial/$f.sh || exit 1
done
python3 -B tools/reproduce/integrity.py
python3 -B tools/r02/history.py
```

The prior spatial, repair, screening, moment and bounds checks passed including the H05-C 768-command control at 17,917 clocks. Restricted Boolean reachability originates in A01 portfolio.py. A05 screened pairs. The two Python audit outputs matched before and after the experiment with SHA-256 digests 7dd2cb930ec815d3415785c949b1ce50b2990348ca4468a141f291aa8c96691a and c936c3dcec7798648fcd5feeafbb8b895e5d5ac5603a09b27f8aa8a9684d4c14 respectively. Retain the prior [archive scope](../bounds/protected.txt). Startup bytes, isolated reset, board revision, oscillator calibration, timing corners, physical A200T qualification and full translation remain open.
