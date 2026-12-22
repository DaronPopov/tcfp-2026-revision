set -euo pipefail
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
a=algorithms/spatial/bounds
r=research/bounds
d=$(mktemp -d)
echo "A07 scratch $d"
bash "$a/long.sh" | cmp - "$r/long.txt"
bash "$a/rtl.sh" | cmp - "$r/rtl.jsonl"
python3 "$a/negative.py" | cmp - "$r/negative.txt"
python3 "$a/limits.py" | cmp - "$r/limits.txt"
bash "$a/bench.sh" "$d"
bash "$a/fast.sh" "$d" >"$d/fast.csv"
for m in native scalar host fast; do
  cols=6
  if [[ $m == fast ]]; then cols=3; fi
  cut -d, -f1-$cols "$d/$m.csv" | cmp - <(cut -d, -f1-$cols "$r/$m.csv")
done
python3 "$a/modelcost.py" | cmp - "$r/cost.csv"
python3 "$a/modelcost.py" sweep | cmp - "$r/sensitivity.csv"
python3 "$a/chart.py" | cmp - "$r/bounds.svg"
bash formal/bounds/build.sh | cmp - "$r/axioms.txt"
echo 'A07 passed'
