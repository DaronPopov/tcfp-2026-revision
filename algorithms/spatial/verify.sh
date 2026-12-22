# Compare regenerated records without writing into either delivery.
set -eu
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
d=$(mktemp -d)
a=algorithms/spatial
r=research/spatial
python3 "$a/search.py" >"$d/search"
cmp "$d/search" "$r/search.json"
python3 "$a/portfolio.py" >"$d/holdout"
cmp "$d/holdout" "$r/holdout.json"
python3 "$a/depend.py" >"$d/support"
cmp "$d/support" "$r/dependency.json"
bash "$a/test.sh" all >"$d/rtl"
cmp "$d/rtl" "$r/rtl.jsonl"
python3 "$a/records.py"
echo "PASS search, model, support, SMT and RTL"
