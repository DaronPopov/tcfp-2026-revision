set -euo pipefail
a=algorithms/spatial/bounds
d=$1
export PYTHONDONTWRITEBYTECODE=1
taskset -c "${CPU:-10}" python3 "$a/measure.py" >"$d/cases" 2>"$d/host.csv" || { tail "$d/host.csv";exit 1; }
for mode in native scalar; do
 flags=()
 if [[ $mode == scalar ]]; then flags+=(-fno-tree-vectorize); fi
 g++ -std=c++20 -O3 -march=native -Wall -Wextra "${flags[@]}" "$a/cpu.cpp" -o "$d/$mode"
 taskset -c "${CPU:-10}" "$d/$mode" <"$d/cases" >"$d/$mode.csv"
done
