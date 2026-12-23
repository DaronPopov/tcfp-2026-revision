set -euo pipefail
ulimit -v 8388608
export PATH=/usr/bin:$HOME/oss-cad-suite/bin:$PATH
root=$(realpath "$1")
mkdir "$root/scale"
yosys -V
verilator --version
for p in "$root"/profiles/*;do
 (
 cd "$p"
 sha256sum --quiet -c source.sha256
 key=$(basename "$p")
 for alg in event early;do
   z=$root/scale/$key$alg
   def=''
   if [[ $alg == early ]];then def=-DFIX;fi
   timeout 120 verilator --lint-only -Wall -Wno-fatal $def --top-module g01_live live.sv core.sv >"$z.lint" 2>&1
   if [[ ${key: -1} == 8 || ${key:0:1} == E ]];then
     timeout 600 yosys -p "read_verilog -defer -sv $def core.sv live.sv; synth_xilinx -family xc7 -top g01_live -flatten -noiopad -noclkbuf; check -assert; tee -o $z.json stat -json" >"$z.log" 2>&1
     echo "$key $alg $(cat verified) $(grep 'Estimated number of LCs:' "$z.log"|tail -1)"
   fi
 done
 )
done
