set -euo pipefail
ulimit -v 8388608
export PATH=$HOME/.cache/ner06/lean-4.19.0-linux/bin:/usr/bin:$HOME/oss-cad-suite/bin:$PATH
f=$PWD/formal/g01
base=$(realpath "$1")
mkdir "$base/formal"
d=$base/formal
if grep -Ew 'sorry|admit|axiom|native_decide' "$f/Geometry.lean";then exit 1;fi
lean --version
timeout 600 lean "$f/Geometry.lean" >"$d/axioms"
cat "$d/axioms"
yosys -V
for key in ES42 NS42 NH62 NS82 NH82;do
 (
 cd "$base/profiles/$key"
 sha256sum --quiet -c source.sha256
 echo "$key $(cat verified)"
 if [[ $key == ES42 ]];then
  timeout 600 yosys -p "read_verilog -formal -sv core.sv $f/local.sv; prep -top rule -flatten; chformal -lower; sat -seq 2 -verify -prove-asserts" >"$d/local"
  grep 'SUCCESS!' "$d/local"
 fi
 for alg in event early;do
   defs=''
   if [[ $key = N* ]];then defs='-D NATIVE';fi
   if [[ $alg = early ]];then defs="$defs -D FIX";fi
   pre="read_verilog -formal -sv $defs core.sv live.sv $f/check.sv; prep -top proof -flatten; chformal -lower"
   file=$d/$key$alg
   timeout 600 yosys -p "$pre; sat -seq 37 -verify -prove-asserts -dump_vcd $file.vcd" >"$file"
   grep 'SUCCESS!' "$file"
   timeout 600 yosys -p "$pre; sat -seq 37 -set-at 1 choose 1 -set-at 8 samples 10 -set-at 19 samples 0 -show t,ready,valid,response,move,pending,exposed,cleared,epoch,take,rst,ring" >"$file.cover"
   grep 'model found:' "$file.cover"
 done
 )
done
