set -euo pipefail
a=algorithms/spatial/features
d=$1
flags=()
if [[ ${A05_MASKED:-0} == 1 ]]; then flags+=(-DA05_MASKED); fi
g++ "${flags[@]}" -O3 -march=native -std=c++20 -fopenmp -Wall -Wextra "$a/bench.cpp" -o "$d/cpu"
default_places="{0},{1},{2},{3}"
export OMP_PROC_BIND=true OMP_PLACES="${PLACES:-$default_places}" OMP_WAIT_POLICY=ACTIVE
cat "$d"/*.fixture | taskset -c "${CPUS:-0-3}" "$d/cpu"
