set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
a=algorithms/spatial/moments
r=research/moments
d=$(mktemp -d)
echo "Offline A06 build $d" >&2
python3 "$a/controls.py" | cmp - "$r/controls.txt"
bash "$a/rtl.sh" | cmp - "$r/rtl.jsonl"
python3 "$a/study.py" "$d" | cmp - "$r/study.jsonl"
g++ -std=c++20 -O1 -Isoftware/emulator/include TCFP-H01/software/oracle.cpp software/emulator/src/model.cpp -o "$d/oracle"
python3 "$a/emulator.py" "$d/oracle" | cmp - "$r/emulator.txt"
bash "$a/bench.sh" "$d" > "$d/host.csv"
cut -d, -f1-3 "$d/host.csv" | cmp - <(cut -d, -f1-3 "$r/host.csv")
python3 "$a/cost.py" | cmp - "$r/cost.csv"
bash formal/moments/build.sh | cmp - "$r/axioms.txt"
echo 'A06 checks passed'
