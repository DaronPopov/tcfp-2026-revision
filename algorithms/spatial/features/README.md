# Channel activity and exact pair screening · A05 v1

From the repository root run the small offline fixture with Python and assertions enabled.

~~~bash
python3 -B algorithms/spatial/features/features.py
~~~

The example uses a word model. It prints eight scores, ten candidate pairs and seven edges per profile. Windows Python launcher equivalent is `py -3 -B algorithms/spatial/features/features.py`. Only Linux was exercised. [Report](../../../research/features/README.md) · [Program and contract](../../../research/features/contract.md) · [Qualification](../../../research/features/gates.md)

## Reproduce the full study

~~~bash
a=algorithms/spatial/features
bash "$a/verify.sh"
sha256sum --quiet -c manifests/features.sha256
python3 -B research/retention/links.py
~~~

The script builds in a temporary directory and keeps it for review. It compares both sets of simulated RTL transactions, regenerates every data case, checks every streamed block with the frozen C++ emulator and runs both CPU thread counts. Timing samples vary. Fixture bytes, answers, task counts, static load distribution, archived analyses and Lean axiom audit must match. The initial masked program remains selectable with A05_MASKED=1. Use a fresh temporary directory if running stages manually.

~~~bash
d=$(mktemp -d)
bash "$a/generate.sh" "$d" > "$d/manifest"
bash "$a/bench.sh" "$d" > "$d/local.csv"
python3 -B "$a/analysis.py"
~~~

The last command prints the derived CSV from **archived** timing samples. Source entry points are [generator and mapper](features.py), [RTL adapter](replay.py), [cross-check](sweep.py), [native executor](bench.cpp), [mutations](controls.py) and [boundary checks](boundaries.py).

## Environment

Linux, Python 3.14.4, Bash, g++ 15.2.0 C++20 with OpenMP, Icarus 12.0, Lean 4.19.0 and pinned R01 Mathlib, Z3 4.13.3 for earlier controls. A05 uses Lean and exhaustive small cases without a new SMT solver claim. One simulator at a time during the new replay, 90 s compile and 650 s execution limits per side, no synthesis. Tested on 61 GiB RAM with 36 GiB disk available. Temporary products and dependency caches are outside Git. The benchmark uses logical cores 0–3, one per physical core on this machine. Override CPUS and PLACES together for another topology. Do not compare wall-clock values across systems as golden data.

From a complete Git worktree use `bash research/features/history.sh` for sealed ancestry. See [reproduction guide](../../../REPRODUCE.md) for the archived digital controls, vendor evidence and external caches. In a disposable checkout run `bash formal/features/paper.sh` to double-build TR-011 with the retained LuaHBTeX 1.22.0 environment and replace only that generated PDF. No connected device or outside service is required.
