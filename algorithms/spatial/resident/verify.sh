set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=algorithms/spatial/resident
r=research/resident
python3 "$a/controls.py" | cmp - "$r/controls.txt"
python3 "$a/report.py" | cmp - "$r/cost.csv"
for n in 2 7; do python3 "$a/report.py" plot "$n" | cmp - "$r/cost$n.svg"; done
bash "$a/rtl.sh" | cmp - "$r/rtl.jsonl"
bash formal/composition/build.sh | cmp - "$r/axioms.txt"
echo 'PASS A04 models, accounting, RTL, frame checks and Lean'
