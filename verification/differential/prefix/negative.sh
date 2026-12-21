set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 tests/negative.py
d=$(mktemp -d)
cp fixtures/negative "$d/stim"
exe=$(head -1 results/vl.log)/obj_dir/Vbench
(cd "$d"; "$exe" >out)
python3 tests/negative.py "$d/out"
gzip -c "$d/out" >results/negative.gz
