# A08 · Offline dynamic networks

[Results](../../../research/dynamic/README.md) · [Predeclared cases](../../../research/dynamic/design.md) · [Evidence](../../../research/dynamic/gates.md)

From the repository root on Linux, with the cached formal dependencies and archives listed in [Reproduce](../../../REPRODUCE.md), use a disposable checkout for publication. No serial connection required. Disable Python optimization so assertions execute.

```bash
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=algorithms/spatial/dynamic
python3 "$a/events.py"
python3 "$a/controls.py"
taskset -c 2-7,12 timeout 900 bash "$a/verify.sh"
bash formal/dynamic/paper.sh
sha256sum --quiet -c manifests/dynamic.sha256
python3 research/retention/links.py
# Historical exports require the full Git repository
bash research/dynamic/history.sh
```

For a fresh experiment export the experimental commit with
`git archive 8939663104506ef4553b41e45b6b1dbfc64e512f | tar -x -C "$empty"`
into a new empty directory. Run through verify.sh there. The seal and paper were added later. The verifier checks exact schedules, controls, model, two compiled simulations, accounting, plot and proof audit. It prints a scratch directory holding new timings. Compare deterministic fields exactly and timing distributions separately. Set CPU to an allowed core and adapt taskset when necessary. Recompute retained repeat results with
`python3 algorithms/spatial/dynamic/analyze.py research/dynamic/repeat | cmp - research/dynamic/repeat/cost.csv`.

The recorded system used Linux x86-64, i7-11700, 61 GiB RAM, Python 3.14.4, GCC 15.2, Icarus 12.0, Z3 4.13.3, Lean 4.19.0 and the project Mathlib cache. Existing LuaLaTeX builds the paper twice in separate directories. Single-core native trials use logical CPU 12 and C++20 -O3 -march=native. No clock lock. Target limits are in design.md. The fresh replay took 107.47 s with GNU time maximum RSS 1,821,432 KiB. Large simulator logs stay in temporary storage. The compact JSONL retains digests and protocol evidence.

## Trace schema

Input rows are side, job, seed base and a sequence of simultaneous replacement lists. Each triple gives row-major tile index, signed raw bias and outgoing enable. work.py builds the native program and independent graph oracle. replay.py checks the profile hashes and runs the byte bench with offline probes. events.csv expands each version including empty frames. The reset column denotes software full placement only. analyze.py pools three process runs. Jobs 0, 1, 2 mean reach, ring, flow.

* cpu1–3.csv prefix each row with side, job, seed base, cadence, method and eviction flag. Each remaining value times 16 streams in ns. Methods 0–3 use generic bitsets, recomputation on change, dirty worklist and generation marks respectively where applicable.
* compact1–3.csv give side, job, seed, cadence, repetition and paired full and prepared batch ns per 256 streams. Method 4 is the full compact bitset. cut1–3.csv retain the earlier generic ablation. Only the compact comparison determines Boolean dominance.
* host.csv gives the same four keys then 11 times in ns per 25 simulated-response application runs. Two warmups excluded. The comparison includes packet construction and parsing. File reads, generating responses and independent audit are outside it.
