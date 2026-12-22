# Offline resident prefix · A03

Run from the repository root. No serial device, synthesis or board is used. [Results](../../../../research/movement/README.md) · [Protocol](../../../../research/movement/contract.md) · [Gate ledger](../../../../research/movement/gates.md)

~~~bash
a=algorithms/spatial/reuse/movement
python3 -B "$a/analysis.py" 7 table
python3 -B "$a/controls.py"
bash "$a/verify.sh"
sha256sum --quiet -c manifests/movement.sha256
~~~

The table uses archived samples. Its last four numeric columns are free transport, base serial, base plus 1 ms and half baud plus 5 ms in milliseconds. To regenerate local timing distributions and compare the saved plots, use a free allowed logical CPU and a disposable output directory.

~~~bash
d=$(mktemp -d)
taskset -c 3 python3 -B "$a/measure.py" time > "$d/host"
taskset -c 3 python3 -B "$a/profile_parts.py" > "$d/parts"
taskset -c 3 python3 -B algorithms/spatial/reuse/cost.py time > "$d/baseline"
for n in 2 7; do
  python3 -B "$a/analysis.py" "$n" | cmp - "research/movement/cost$n.svg"
done
~~~

Use Linux, Bash, Python 3.14.4 with assertions, g++ 15.2.0 C++20 -O1, Icarus 12.0 and Lean 4.19.0 with the R01 Mathlib cache. [External dependencies](../../../../REPRODUCE.md) include Z3 4.13.3 for A02 and LuaHBTeX 1.22.0 with retained fonts and format. Build one simulation at a time, 90 s compile and 650 s execution limits per profile. Use a disposable export for the TR-009 double build (replaces only its PDF).

~~~bash
bash formal/movement/paper.sh
sha256sum --quiet -c manifests/movement.sha256
~~~

Use a full Git worktree for the historical audit. Preserve the continuation symlink. No Windows validation was performed.

~~~bash
bash research/movement/history.sh
bash algorithms/spatial/verify.sh
bash algorithms/spatial/reuse/reproduce.sh
~~~
