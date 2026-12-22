set -eu
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
a=algorithms/spatial/reuse
r=research/reuse
d=$(mktemp -d)
python3 "$a/planner.py"
python3 "$a/audit.py" > "$d/audit"
cmp "$d/audit" "$r/audit.json"
python3 "$a/symbolic.py" > "$d/smt"
cmp "$d/smt" "$r/smt.jsonl"
bash "$a/test.sh" > "$d/rtl"
cmp "$d/rtl" "$r/rtl.jsonl"
python3 "$a/cost.py" > "$d/paired"
cmp "$d/paired" "$r/paired.csv"
echo 'PASS model, witnesses, bounded queries, both frozen RTL streams and paired records'
python3 "$a/crosscheck.py" > "$d/controls"
cmp "$d/controls" "$r/crosscheck.txt"
for n in 2 7; do
  python3 "$a/plot.py" "$n" | cmp - "$r/prefix$n.svg"
done
