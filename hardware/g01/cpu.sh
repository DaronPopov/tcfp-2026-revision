set -euo pipefail
d=$1/cpu
mkdir "$d"
lscpu >"$d/host"
g++ --version
g++ -std=c++20 -march=native -O3 -Wall -Wextra -Werror hardware/g01/native.cpp -o "$d/native"
python3 hardware/g01/cpu.py "$1" >"$d/input"
for j in 1 2 3;do
 timeout 300 taskset -c 12 "$d/native" <"$d/input" |gzip -n >"$d/native$j.csv.gz"
 gzip -dc "$d/native$j.csv.gz"|wc -l
done
