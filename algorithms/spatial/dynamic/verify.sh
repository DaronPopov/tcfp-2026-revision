set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=algorithms/spatial/dynamic
r=research/dynamic
d=$(mktemp -d)
echo "Scratch $d"
python3 "$a/events.py" | cmp - "$r/streams.jsonl"
python3 "$a/controls.py" | cmp - "$r/controls.txt"
bash "$a/rtl.sh" | cmp - "$r/rtl.jsonl"
bash "$a/bench.sh" "$d"
python3 "$a/analyze.py" "$d" >"$d/cost.csv"
cut -d, -f1-4,13-24 "$d/cost.csv" | cmp - <(cut -d, -f1-4,13-24 "$r/cost.csv")
python3 "$a/analyze.py" | cmp - "$r/cost.csv"
python3 "$a/detail.py" | cmp - "$r/events.csv"
python3 "$a/plot.py" | cmp - "$r/cost.svg"
bash formal/dynamic/build.sh | cmp - "$r/axioms.txt"
echo 'A08 passed'
