set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=algorithms/spatial/reuse/movement
r=research/movement
python3 "$a/controls.py" | cmp - "$r/controls.txt"
python3 "$a/measure.py" | cmp - "$r/ledger.jsonl"
bash "$a/rtl.sh" | cmp - "$r/rtl.jsonl"
bash formal/movement/build.sh | cmp - "$r/axioms.txt"
echo 'PASS controls, accounting, byte streams, RTL and Lean'
