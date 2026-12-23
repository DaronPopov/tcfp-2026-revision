# Recreate the digital campaign in an empty user-supplied scratch root.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
ulimit -c 0
ulimit -v 25165824
b=$(realpath "$1")
export TMPDIR=$b
a=hardware/g01
mkdir "$b/profiles" "$b/tables" "$b/logical"
ln -s "$b/profiles" "$b/logical/profiles"
python3 "$a/anchors.py" |cmp - research/g01/anchors.txt
timeout 700 bash hardware/p03/verify.sh "$b/control" >"$b/replay" 2>&1
for alg in event sweep early;do bash hardware/p03/sim.sh "$b/control" 8 "$alg";done
timeout 120 vvp "$b/control/binary" +data="$b/control/v7" >"$b/control/binary.log"
(cd "$b/control";sha256sum --quiet -c "$OLDPWD/research/p03/inputs.sha256")
python3 "$a/metrics.py" "$b/graphs"
for f in metrics.csv catalog.csv hierarchy.json orientations.csv;do cmp "$b/graphs/$f" "research/g01/$f";done
python3 "$a/replay.py" "$b/profiles" "$b/control" ES42 ES47 NS42 NS47 NH62 NH67 NS82 NS87 NH82 NH87 EH62 EH67 ES82 ES87 EH82 EH87 ES48 NS48 NH68 NS88 NH88 >"$b/tests"
python3 "$a/wires.py" "$b"
python3 "$a/streams.py" "$b"
python3 "$a/adapt.py" "$b/drivers"
python3 formal/g01/finite.py >"$b/finite"
bash formal/g01/run.sh "$b" >"$b/formal.log"
cmp "$b/formal/axioms" research/g01/axioms.txt
bash formal/g01/directed.sh "$b" ES42 NS42 NH62 NS82 NH82 ES47 NS47 NH67 NS87 NH87 >"$b/pins.log"
python3 formal/g01/scans.py "$b" >"$b/scans.csv"
cmp "$b/scans.csv" research/g01/scans.csv
python3 hardware/g01/qualification.py "$b" >"$b/qualified"
python3 formal/g01/mutate.py "$b" >"$b/mutations.csv"
cmp "$b/mutations.csv" research/g01/mutations.csv
bash "$a/scale.sh" "$b/logical" >"$b/logical/scales"
bash "$a/cpu.sh" "$b" >"$b/cpu.log" 2>&1
python3 "$a/summary.py" "$b" "$b/tables"
python3 "$a/matrix.py" "$b" "$b/tables"
python3 "$a/wave.py" "$b" "$b/tables"
