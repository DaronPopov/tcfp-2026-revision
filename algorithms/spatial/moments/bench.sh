set -euo pipefail
a=algorithms/spatial/moments
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$a/bench.cpp" -o "$1/bench"
for name in fixture dense sparse; do taskset -c "${CPU:-3}" "$1/bench" "$1/$name"; done
