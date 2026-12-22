set -euo pipefail
d=$1
g++ -std=c++20 -march=native -O3 -Wall -Wextra hardware/p03/native.cpp -o "$d/native"
for i in 1 2 3;do
 cat "$d"/live{2,7,8}|taskset -c 12 "$d/native" >"$d/native$i.csv"
done
