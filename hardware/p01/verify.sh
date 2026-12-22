set -euo pipefail
a=hardware/p01
r=research/p01
d=$(mktemp -d)
echo "$d"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
iverilog -g2012 -s unit_test -o "$d/unit" "$a"/{tile,unit}.sv
vvp "$d/unit"
for variant in A B; do
 p="$d/$variant"
 mkdir "$p"
 if [[ $variant = A ]];then
   cp "$a/tile.sv" "$p/"
   python3 "$a/model.py" "$p"
   python3 "$a/mutations.py" "$p" >"$p/mutations"
   cmp "$r/mutations.txt" "$p/mutations"
 else
   sed 's/assign cut=selected/assign cut=(|x) \&\& selected/' "$a/tile.sv" >"$p/tile.sv"
   python3 "$a/model.py" "$p" B
 fi
 for n in 2 7; do
   iverilog -g2012 -s tb -Ptb.N=$n -o "$p/s$n" "$p/tile.sv" "$a"/{core,test}.sv
   vvp "$p/s$n" +data="$p/v$n" >"$p/log$n"
   grep -q '^PASS' "$p/log$n"
   if [[ $variant = A ]];then diff <(grep '^P ' "$p/log$n") <(grep '^P ' "$r/log$n");fi
 done
 python3 "$a/audit.py" "$p"
done
cmp "$d/A/events.csv" "$r/events.csv"
python3 "$a/results.py" |cmp - "$r/results.csv"
bash formal/p01/sat.sh >"$d/sat"
grep 'SUCCESS' "$d/sat"
bash formal/p01/build.sh |cmp - "$r/axioms.txt"
echo PASS
