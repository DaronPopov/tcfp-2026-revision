# Reproduce offline

[P04 trace and power checks](hardware/p04/README.md). Verify this revision with `sha256sum --quiet -c manifests/p04.sha256`.

[P03 live replay and TR-017](hardware/p03/README.md). Verify the P03 manifest in its own revision.

[P02 offline replay and TR-016](hardware/p02/README.md). Check the P02 revision with `sha256sum --quiet -c manifests/p02.sha256`.

[P01 prototype and TR-015](hardware/p01/README.md). Verify the P01 revision with `sha256sum --quiet -c manifests/p01.sha256`. Run older seals in their own archived revisions.

## Dynamic dependency networks

[Run A08 and rebuild TR-014](algorithms/spatial/dynamic/README.md). Verify with `sha256sum --quiet -c manifests/dynamic.sha256`.

## Pre-resident computation and bounds

[Replay A07, inspect budgets and rebuild TR-013](algorithms/spatial/bounds/README.md). In the archived A07 export the seal is `manifests/bounds.sha256`.

## Resident signed moments

[Run A06 and rebuild TR-012](algorithms/spatial/moments/README.md). In the A06 export verify with `sha256sum --quiet -c manifests/moments.sha256`.

## Channel screening

Run `python3 -B algorithms/spatial/features/features.py` for the small example. [A05 replay and prerequisites](algorithms/spatial/features/README.md) cover simulation, proofs, timing and TR-011. In the original A05 export check its seal with `sha256sum --quiet -c manifests/features.sha256`.

## Resident applications

Run `python3 -B algorithms/spatial/resident/pipeline.py` for two examples. [Rebuild A04](algorithms/spatial/resident/README.md). Earlier navigation seals apply at their original Git revisions.

## Full-observation replay

Run `bash algorithms/spatial/reuse/movement/verify.sh` with the [A03 dependencies](algorithms/spatial/reuse/movement/README.md).

## Retained-state example

~~~bash
python3 -B algorithms/spatial/reuse/planner.py
bash algorithms/spatial/reuse/reproduce.sh
~~~

See [A02 dependencies and proof builds](algorithms/spatial/reuse/README.md).

Work from the repository root on Linux with Bash, Python 3.14 and assertions enabled. The scripts below run models or simulations only. Historical hardware launchers must stay inactive.

## One example or the digital suite

~~~bash
python3 -B algorithms/spatial/example.py
python3 -B algorithms/spatial/records.py
sha256sum --quiet -c manifests/spatial.sha256
bash algorithms/spatial/verify.sh
~~~

The example needs only Python. The suite also uses g++ 15.2, Icarus 12.0 and Z3 4.13.3. It checks fixed training and holdout records, bounded two-run queries and 62 controller runs against frozen C++ and Python. Each run builds in temporary storage. See [test details](algorithms/spatial/README.md).

## Proofs and papers

Use a disposable checkout and the pinned Lean 4.19.0 dependencies. The original Linux setup has the R01 Lake package cache, LuaHBTeX 1.22.0, Latin Modern and DejaVu fonts and a retained LaTeX format. The [R01 guide](CONTRIBUTING.md) documents prerequisites. Set PACKAGES to a matching Lake packages directory if necessary. Toolchains and generated vendor products are external.

~~~bash
source tools/reproduce/env.sh
d=$(mktemp -d)
bash formal/spatial/build.sh > "$d/axioms"
cmp "$d/axioms" research/spatial/axioms.txt
bash tools/r02/formal.sh > "$d/hardware"
cmp "$d/hardware" results/r02/trust.txt
bash formal/spatial/paper.sh
sha256sum --quiet -c manifests/spatial.sha256
~~~

The paper driver builds TR-007 twice and compares the bytes. Its generated output replaces only TR-007 in the disposable checkout. Other TeX or font versions can change the result. Original reports and source packages retain their own revision identities.

## Frozen reference and archives

~~~bash
bash research/dynamic/history.sh
python3 -B research/retention/links.py
~~~

Use a Git clone containing A07 and its ancestry. The first script exports A07, A06, A05, A04, A03, A02, A01-ORG, R02 and R01 to temporary directories, verifies their original manifests against the original reader guides, regenerates the R02 catalogs in the export, replays the measurement audit and simulates the existing two-reset bench. The A01 reader guides have their own seal. Never update an older expected hash to validate them.

On the original workstation only, also run the following read-only audits. They need the [historical roots](research/archive/roots.json), archived implementation caches and tools. The H01 preload check must report exactly its [four recorded differences](R02-LEDGER.md).

~~~bash
python3 -B tools/reproduce/integrity.py
python3 -B tools/r02/history.py
~~~

For the original H05 analysis alone use `python3 -B tools/r02/replay.py`. It reconstructs acquisition order from UTC headers and edits disposable copies. Preserve the relative continuation symlink. The [retention guide](research/retention/README.md) explains how to recover any original path. H05-C historical throughput does not time the spatial examples.
