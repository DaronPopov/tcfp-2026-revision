set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
ulimit -c 0
a=algorithms/spatial/dynamic
d=$1
taskset -c "${CPU:-12}" python3 "$a/measure.py" >"$d/fixtures" 2>"$d/host.csv" || { tail "$d/host.csv"; exit 1; }
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$a/bench.cpp" -o "$d/cpu"
for i in 1 2 3; do taskset -c "${CPU:-12}" "$d/cpu" <"$d/fixtures" >"$d/cpu$i.csv"; done
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$a/ablate.cpp" -o "$d/cut"
for i in 1 2 3;do taskset -c "${CPU:-12}" "$d/cut" <"$d/fixtures" >"$d/cut$i.csv";done
g++ -O3 -march=native -std=c++20 -Wall -Wextra -DCOMPACT "$a/ablate.cpp" -o "$d/compact"
for i in 1 2 3;do taskset -c "${CPU:-12}" "$d/compact" <"$d/fixtures" >"$d/compact$i.csv";done
