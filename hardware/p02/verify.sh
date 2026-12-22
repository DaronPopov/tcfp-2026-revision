set -euo pipefail
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
a=hardware/p02
r=research/p02
d=$(mktemp -d)
echo "$d"
timeout 300 bash hardware/p01/verify.sh >"$d/control"
grep '^PASS$' "$d/control"
timeout 300 bash "$a/sim.sh" "$d"
python3 "$a/mutations.py" "$d" |cmp - "$r/mutations.txt"
mkdir "$d/cpu"
cp "$r/cpu/cost.csv" "$d/cpu/"
python3 "$a/analyze.py" "$d"
for f in ledger summary;do cmp "$r/$f.csv" "$d/$f.csv";done
timeout 300 bash formal/p02/sat.sh >"$d/sat"
grep SUCCESS "$d/sat"
timeout 300 bash formal/p02/build.sh |cmp - "$r/axioms.txt"
mkdir "$d/repeat"
timeout 300 bash algorithms/spatial/dynamic/bench.sh "$d/repeat"
python3 algorithms/spatial/dynamic/analyze.py "$d/repeat" >"$d/repeat/cost.csv"
echo VERIFIED
