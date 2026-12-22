# P02 · digital reproduction

[Design and decision](../../research/p02/README.md) · [Frozen criteria](../../research/p02/plan.md) · [Qualification](../../research/p02/gates.md)

Run at the repository root on the existing Linux workstation. These are offline simulations and Vivado batch implementations only. The pinned Lean and Mathlib cache, historical archives and CPU affinity are as in the [P01 recipe](../p01/README.md). No deployment path. New output directories must be empty. The tools never require serial or board access.

## Functional checks

```bash
set -eo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=hardware/p02
r=research/p02
d=$(mktemp -d)
bash "$a/verify.sh" | tee "$d/verification"
v=$(head -1 "$d/verification")
(cd "$v"; sha256sum --quiet -c "$OLDPWD/research/p02/vectors.sha256")
for bench in stall unit;do
  iverilog -g2012 -o "$d/$bench" "$a"/{tile,core,shell}.sv "$a/$bench.sv"
  vvp "$d/$bench"
done
python3 "$a/audit.py"
python3 "$a/plots.py" | cmp - "$r/plots.svg"
python3 "$a/service.py" | cmp - "$r/service.svg"
bash formal/p02/paper.sh
sha256sum --quiet -c manifests/p02.sha256
python3 research/retention/links.py
```

The functional run independently reconstructs P01 events and their BFS/ranked answers, invokes unchanged P01 tests including the 18-step SAT control, then simulates B1, B2 and FIXED. It checks all output phases every version even where only every fourth is required. Cadence duplication in the accounting does not multiply unique test coverage. Historical data remain in research/dynamic and research/p01. CPU replay timings go to the printed scratch directory under repeat. Never overwrite expected data. Use Linux GCC 15.2, Python 3.14.4, Icarus 12, Yosys 0.62+55, Lean 4.19.0 and Vivado 2025.2. The P01 script requires logical CPU 12 or its CPU override. Heavy implementation and gate simulations run sequentially, with 24 GiB virtual limit. Check at least 10 GiB disk reserve.

## Offline profile builds

```bash
bash "$a/route.sh" "$d/b12" 2 B1 20
bash "$a/route.sh" "$d/b22" 2 B2 20
bash "$a/route.sh" "$d/b27" 7 B2 11.765
# FIXED generator emits its own core and tile in the simulation scratch tree.
( cd "$v/F"; mkdir "$d/f2"; cd "$d/f2"; ulimit -v 25165824
  /usr/bin/time -v -o usage timeout 900 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$v/F/route.tcl" -tclargs 2 FIXED 20 >console 2>&1 )
```

Each variant uses the single shell. B1 reads ../p01/core.sv and ../p01/tile.sv. B2 uses local core.sv and tile.sv. FIXED uses the generated files only. The script creates a single sys clock after synthesis, as in the baseline, with rising-edge logic and falling-edge client delays. Default strategy, no seed sweep. The shell must be integrated with synchronous upstream and downstream logic satisfying the stated aperture before use elsewhere. Inspect routed designs and run XSim from the repo root, for example on B2 side two.

```bash
bash "$a/inspect.sh" "$d/b22"
for kind in synth net timed; do
  timeout 300 bash "$a/net.sh" "$d/b22" 2 "$kind" "$v" B2 >"$d/$kind.out" 2>&1
done
```

Use corresponding directory, N and macro B1 or B2. Keep XSim logs and inspect timing warnings even if the bench reaches PASS. Reports can be normalized by collect.py with the scratch parent followed by directory names in a disposable export. Source checkpoints for forensics.sh and library.sh are outside Git in /tmp/p01lab/b2 and b7. Forensics requires those specific P01 raw.sha256 identities. An independently rebuilt checkpoint will differ and must be compared separately. Original audits available in research/p02/old2 and old7. In a checkout with full history run research/dynamic/history.sh and check each historical seal in its own archived revision, including A08 dynamic.sha256 and P01 p01.sha256. The P01 hash listing omits the single H05-resume symlink, which has its own target check.

## Pin contract

Only drive through the synchronous pins. At startup hold rst high across two rising edges, then release it for a recovery edge. Reset overrides acceptance, cancels occupied buffers and prohibits interpreting old responses. Present valid with a stable batch until ready at a rising edge. Bits 32i through 32i+31 of values are signed bias i, selected by sel[i] with sender flag flags[i]. Modes 0,1,2 mean ranked OR, ring OR, ranked signed. Issue init_req first. When response is high sample the epoch, configured, error, cleared and phases together. Assert take to release that response. No next acceptance until the following edge. Use the epoch as expected on the next update. Queries have query high and do not advance epoch. Init plus query and mode 3 are invalid. A stale or malformed update gives error with no application edit. Reset and reinitialize after lost correlation. Eight-bit modulo correlation assumes one ordered session, never a persistent identity. The stall example submits a removal during previous work and keeps it stable until accepted. Internal debug signals capture the preceding work edge and are separate from immutable result fields.

## Selected implementation and audit

Run the following once per path after the base builds. The alternate command tries the original clock first. Its 14 ns branch did not execute in this delivery. Use a fresh output root when repeating a build. A new checkout of 177f771 reproduced the functional tests, CPU harness and B1 two-side route independently.

```bash
bash "$a/alt.sh" "$d/b27" "$d/alt7" 14
for build in b12 b27 alt7 f2;do bash "$a/inspect.sh" "$d/$build";done
for spec in b12:2:B1 b27:7:B2 alt7:7:B2 f2:2:FIXED;do
  IFS=: read -r build n macro <<< "$spec"
  for kind in synth net timed;do
    test -f "$d/$build/$kind.v" || continue
    timeout 300 bash "$a/net.sh" "$d/$build" "$n" "$kind" "$v" "$macro" >"$d/$build/$kind.out" 2>&1
  done
done
python3 "$a/compare.py" "$d" "$v" b12:B12:synth b12:B12:net alt7:B27:net b27:B27:synth
python3 "$a/economics.py" | cmp - "$r/budgets.csv"
bash "$r/history.sh"
```

Timing simulation is optional for comparator and discarded profiles. The run ledger gives the exact set actually tested. Use collect.py in a disposable checkout with the scratch root and build names to export trimmed evidence. Raw hashes refer to external files, including timestamps. Use portable numerical comparisons across builds. Run the P02 seal from the delivery revision and old seals from their own commits.
