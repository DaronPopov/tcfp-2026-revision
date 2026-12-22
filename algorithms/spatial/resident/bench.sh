set -eu
a=algorithms/spatial/resident
d=$(mktemp -d)
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$a/cpu.cpp" -o "$d/ref"
taskset -c "${CPU:-3}" python3 -B "$a/times.py" "$d/ref"
