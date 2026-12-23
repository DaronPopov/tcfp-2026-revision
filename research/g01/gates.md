# G01 qualification ledger

The commands below use the variables and order from the [reproduction guide](../../hardware/g01/README.md). The table separates qualification of a procedure from success of a performance objective. Logs inside [qualification.tar.gz](qualification.tar.gz) are relative to the original scratch root. No grade authorizes further work.

|Gate|State|Check and boundary|
|---|---|---|
|G01|PASS|bash hardware/g01/protect.sh and bash hardware/p04/history.sh. See protection and history in the qualification archive, [inventory](protected.sha256.gz) and [chain](provenance.md). P04 0075d02 is the branch parent.|
|G02|PASS|python3 hardware/g01/anchors.py. [Raw recomputation](anchors.txt), 23 historical P03 input and transcript hashes, [plan](plan.md) committed at ecb325a.|
|G03|PASS|metrics.py and generate.py. [64 square descriptors](catalog.csv) with independent receiver check, [bit order and alias policy](geometry.md). Open boundaries are graph-only.|
|G04|PASS|metrics.py, formal/g01/finite.py. [Distances and growth](metrics.csv), ranked span, SCC, cut upper bounds and finite counterexamples. Dependency proofs have [stated premises](refinement.md).|
|G05|PASS|replay.py and summary.py. [Whole-application oracle](../../hardware/g01/oracle.py). E invariance, native cyclic closure and [13 differing ranked observations](pools.csv) on each large eight-port design.|
|G06|PASS|verify.sh and physical.py. E-S4 matches historical live service and counters, plus direct map and tag checks. [Changed area and timing](routes.csv) belong to the scalar specialization. Inactive E variants have separate logical syntheses only.|
|G07|PASS|verify.sh. H6 and S8, E and N, both sizes and both engines. [Elaborated closures](profiles.tar.gz), [work](work.tar.gz) and [active masks](geometry.md).|
|G08|PASS|metrics.py and mutate.py. H8 port 6/7, [directional distances](orientations.csv), [defect and duplicate tests](mutations.csv). S8 has the same unlabelled adjacency.|
|G09|PASS|metrics.py. [Weighted gateway model](hierarchy.json), 24 extra registered directions. Unchanged diameter fails the pilot criterion. RTL, arbitration, timing and power NOT RUN.|
|G10|PASS|bash formal/g01/run.sh. [19 Lean declarations](../../formal/registry/g01.md), [axioms](axioms.txt), one local SAT proof and ten scheduled two-square proofs. Cover witnesses in bounds/formal. Universal translation and full RTL induction remain open.|
|G11|PASS|directed.sh, mutate.py and qualification.py. Held replies, reset, concurrent arrivals, reseeding, tag mismatches and wraps. [Two initial escapes and follow-up](refinement.md). Independent FIFO and gateway stalls N/A.|
|G12|PASS|P03 verify.sh plus G01 replay.py. Side two, 999 historical shell records separate from 1,452 live frames per configuration. Aliases give degree two or three. [Directed scan controls](scans.csv).|
|G13|PASS|Same checks on side seven. [Per-version traces](work.tar.gz), [held-out cases](costs.csv), [timed and functional telemetry](pins.csv). No extrapolation to arbitrary rules.|
|G14|PASS|replay.py, cpu.sh and summary.py. Matched dense early stop with proved caps, [CPU measurements](cpu.csv) and [comparison](native.csv). Input-cold and hot windows, no CPU energy.|
|G15|PASS|route.sh and physical.py. [Ten 2×2 builds](routes.csv) met 20 ns on xc7a35tcpg236-1 under the P03 peer aperture.|
|G16|PASS|Same commands, ten 7×7 builds met 11.765 ns on xc7a200tfbg484-1. [Original reports](routes.tar.gz) include the disclosed OOC warnings.|
|G17|PASS|links.sh, path_summary.py, trace.sh and pin_audit.py. [Register paths](paths.csv), [active endpoints](link_delay.csv), [resources](fabric.csv), [placement](placement.csv.gz) and [netlist transcripts](traces.tar.gz). Tool-selected SDF sample only.|
|G18|PASS|summary.py and decision.py. [Frame counters](work.tar.gz), [offered intervals](arrivals.csv.gz), [complete cost](efficiency.csv) and [accounting](refinement.md). Excludes off-chip transfer.|
|G19|FAIL|QG-LATENCY. [Paired screens](screens.csv). E does not change clocks. The best eligible native reduction is 144 of 879 clocks, below 20%.|
|G20|PASS|trace.sh, power.sh, energy.py, switching.py. [Coverage](coverage.csv), [bus transitions](bus.csv) and [raw power](power.tar.gz). Deliberately wrong hierarchy and time controls rejected.|
|G21|PASS|energy.py and offline.py. [Windows](windows.csv), [paired sensitivity](pairs.csv) and [method](method.md). Own duration, paced arrival and configured idle are disjoint analyses.|
|G22|PASS|QG-ENERGY on native loss only. [Screen calculations](screens.csv) and [repeat](repeat.csv). QG-COMPARE separately FAIL for matched event versus early stop. No E shortcut or measured energy claim.|
|G23|PASS|scale.sh and metrics.py. [64-site RTL and Yosys](scale.csv), 196-site graph-only, [cost and Pareto comparison](efficiency.csv). Larger routes NOT RUN.|
|G24|PASS|verify.sh from independent exports, offline.py, external.py, paper.sh and python3 research/retention/links.py. [Export audit](reproduction.md), [digital receipts](digital.tar.gz), [fresh implementation](fresh.tar.gz), [TR-019](../../docs/pdf/TR-019.pdf) and [document digests](document.sha256). Two repeat process receipts incomplete. Digital outputs, timings and modeled power independently checked.|
|G25|PASS|bash hardware/g01/protect.sh, sha256sum -c manifests/g01.sha256, git diff --check against P04, git status --porcelain, git worktree list and read-only git ls-remote. [Protected chain](provenance.md), [delivery manifest](../../manifests/g01.sha256) and [external hashes](external.sha256). Four H01 gaps retained. Only G01 additions and five navigation updates. Local handoff with no board action, remote write or running experiment.|

## Decision by claim

* **Logical graphs and Boolean RTL pass** on the stated descriptors and checked schedules. The ranked difference and cyclic alarm are distinct problems. Full RTL equivalence remains open.
* **Timing passes** at the two registered peer boundaries for the 20 named builds. System and board timing are outside scope.
* **Native propagation improves** for the cyclic alarm. Equivalent P03 application acceleration fails. The native reduction also misses QG-LATENCY.
* **Modeled total energy passes** on native cyclic loss for S8 and H8 event versus native event S4 at each design's own completion. The fixed-horizon differences are inconclusive.
* **Matched early stop remains preferable.** QG-COMPARE fails on both predeclared selections. There is no event crossover, physical energy claim or next-pass authorization.
