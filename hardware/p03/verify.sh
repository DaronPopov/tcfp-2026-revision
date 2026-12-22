set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
ulimit -c 0
a=hardware/p03
r=research/p03
d=$1
mkdir "$d"
python3 hardware/p01/model.py "$d"
python3 "$a/oracle.py" "$d"
cmp "$d/events.csv" research/p01/events.csv
for n in 2 7;do
 for build in mixed old event sweep early;do
  echo "$n $build"
  bash "$a/sim.sh" "$d" "$n" "$build"
 done
done
python3 "$a/analyze.py" "$d" 2 7
iverilog -g2012 -s tb -o "$d/binary" "$a"/{core,tile,shell,binary,binary_test}.sv
timeout 120 vvp "$d/binary" +data="$d/v7"
iverilog -g2012 -s race -o "$d/race" "$a"/{core,tile,live,race}.sv
timeout 60 vvp "$d/race"
mkdir "$d/mutations"
cp "$d"/{live2,v2} "$d/mutations/"
python3 "$a/mutate.py" "$d/mutations" | cmp - "$r/mutations.txt"
timeout 300 bash formal/p03/sat.sh >"$d/sat"
test "$(grep -c 'SUCCESS!' "$d/sat")" = 3
timeout 300 bash formal/p03/build.sh | cmp - "$r/axioms.txt"
bash "$a/cpu.sh" "$d"
echo VERIFIED
