# Offline reproduction through H05

Run from a clean Linux checkout using Bash, Python 3.11 or newer with assertions enabled, GNU coreutils and Icarus 12. The following checks need no connected device. Historical programming, reset and serial scripts are evidence only. Their approvals have expired.

## Portable evidence

~~~bash
set -eu
sha256sum --quiet -c manifests/R02.sha256
python3 tools/r02/replay.py > /tmp/tcfp-replay.txt
cmp results/r02/replay.txt /tmp/tcfp-replay.txt
bash tools/r02/two.sh
~~~

The seal hashes tracked regular files except itself. Git stores the relative link from TCFP-H05-resume/C/profiles to the H05 checkpoint. The archive originally used an absolute link. Preserve symlinks. The replay script works on temporary copies, resolves the archived H02 paths there and restores acquisition order from raw UTC headers because Git drops modification times. It checks H05 gate references, compares digital traces, regenerates both physical audit tables and checks the paired distributions. Expected simulated epochs are 1, 2 and 3. That test models controlled reset intervals only.

## Proofs and publications

Use a disposable checkout for generated outputs. The original workstation has Lean 4.19.0, the pinned Mathlib dependencies and LuaHBTeX with the R01 format, fonts and TeX tree. Set PACKAGES to a compatible Lake packages directory if using a different dependency cache. The [R01 guide](CONTRIBUTING.md) describes the workstation prerequisites. The [provisioner](tools/documentation/provision.sh) records Ubuntu package extraction. It needs package indexes and network access when provisioning a new cache.

~~~bash
source tools/reproduce/env.sh
bash tools/r02/formal.sh > "$W/tmp/r02-trust.txt"
cmp results/r02/trust.txt "$W/tmp/r02-trust.txt"
python3 tools/r02/catalog.py
bash tools/r02/paper.sh
sha256sum --quiet -c manifests/R02.sha256
~~~

The formal script builds the canonical package with Lake and rechecks hardware files separately, adding axiom queries to temporary copies. The catalog reads source statements and the trust log. The paper driver compiles the editable supplement twice in separate directories with two passes each and compares bytes. Different font and tool versions can change PDF output. The six original R01 PDFs remain sealed.

## Workstation archives

The original NER-01 through NER-06 trees, baseline archive, earlier Lean package, build caches, vendor models, generated netlists and routed checkpoints remain external. See [roots](research/archive/roots.json), [historical index](manifests/historical-index.json), [profile manifests](hardware/profiles/README.md) and [checked lists](results/r02/history.txt). The current Lean sources, R01 registry and publications, H01 through H05 deliveries, bitstreams, constraints, raw sessions and continuation are tracked. Absolute paths in signed records and the eight sibling NER links in README and CONTRIBUTING require the original workstation layout. Raw board identifiers bind the measured sessions to the device.

~~~bash
set -eu
python3 -B tools/reproduce/integrity.py
python3 -B tools/r02/history.py
d=$(mktemp -d)
git archive 77052a3 | tar -x -C "$d"
(cd "$d" && sha256sum --quiet -c manifests/R01.sha256)
~~~

The R01 seal applies to its original revision, including the original reader guides. The hardware audit resolves H03 working-slot reuse and reconstructs the rejected H04-R2 command interface in temporary storage from the D1 source and archived patch. The only authorized gap is the [H01 preload list](R02-LEDGER.md). Use the final H01 manifest for the delivered bytes.

## Publication verification

On the original main checkout with authenticated GitHub CLI, run **bash tools/r02/sync.sh** after publication. It checks the private repository, H02 parent, remote main, local HEAD, clean status and content seal. The resulting receipt carries the commit hash outside the commit it verifies.
