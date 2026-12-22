# A07 · offline bounds and replay

Start at the repository root with Python 3.14.4. The first command prints the paired timing table from archived traces. The other two run negative cases, a bounded schedule search and service checks. None needs hardware.

~~~bash
a=algorithms/spatial/bounds
python3 -B "$a/modelcost.py"
python3 -B "$a/negative.py"
python3 -B "$a/limits.py"
~~~

Program IDs are offset, trajectory and delay, version 1. [Generator and oracle](work.py) · [Residency, lane lifetimes and observations](../../../research/bounds/README.md) · [Axioms](../../../research/bounds/axioms.txt) · [Decision](../../../research/bounds/decision.md)

## Fresh Linux replay

Use the pinned Lean 4.19.0 cache and LaTeX environment described in [reproduction](../../../REPRODUCE.md). Icarus Verilog 12.0, g++ 15.2.0, C++20, Bash, Python standard library and taskset. The specialized M061 test uses a little-endian target and GCC builtins. CPU=10 selects the benchmark core. Change it for a different CPU set and record the change. Keep assertions enabled.

~~~bash
set -eo pipefail
export PYTHONDONTWRITEBYTECODE=1
bash research/bounds/history.sh
t=$(mktemp -d)
git archive HEAD | tar -x -C "$t"
cd "$t"
sha256sum --quiet -c manifests/{bounds,spatial}.sha256
timeout 900 taskset -c 2-7,10 bash algorithms/spatial/bounds/verify.sh
bash formal/bounds/paper.sh
python3 research/retention/links.py
sha256sum --quiet -c manifests/bounds.sha256
~~~

The script prints disposable directories, checks the entire transaction stream against the archived SHA-256 or exact trace and regenerates the benchmark results. Timing samples vary. The analysis checks archived values, while new runs must match outputs, workloads and repetition counts. The timer probe builds separately with g++ -O3 -march=native timer.cpp. No vendor tools. The simulator deadline is 650 seconds per elaboration run. [Resource log](../../../research/bounds/resources.txt) records the actual baseline group, new simulation, fresh replay and benchmark in that order.

For prior controls, export b65d0d2d1eaaf0e9b9eb067a2c4ec05ee5bafab4 separately and run in that export.

~~~bash
set -eo pipefail
sha256sum --quiet -c manifests/{moments,spatial}.sha256
for entry in moments/verify verify reuse/reproduce reuse/movement/verify resident/verify features/verify; do
  bash "algorithms/spatial/$entry.sh"
done
~~~

The original workstation checks additionally use tools/reproduce/integrity.py and tools/r02/history.py with their archived directories. Missing caches must stay visible. The history script checks original navigation at each revision. The A07 seal covers new and updated files except itself.
