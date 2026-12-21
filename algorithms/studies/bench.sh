set -eu
d=$(mktemp -d)
g++ -O3 -march=native -std=c++20 algorithms/baseline.cpp -o "$d/cpu"
"$d/cpu" <results/lean.in >results/cpu.csv
python3 - <<'PY'
import csv,statistics,collections
times=collections.defaultdict(list)
for t,n,k,v in list(csv.reader(open('results/cpu.csv')))[1:]:
 times[t,int(n)].append(int(v)/100/int(n))
for k,v in times.items():print(k,len(v),min(v),statistics.median(v),max(v))
PY
