set -euo pipefail
a=hardware/p03
d=$1
n=$2
v=$3
defs=()
src=$a
bench=live_test
input=live
case $v in
 old) if [[ $n == 2 ]];then src=hardware/p01;defs=(-DOLD1);else src=hardware/p02;defs=(-DOLD2);fi;;
 mixed) bench=replay;input=v;;
 sweep) defs=(-DFIX);;
 early) defs=(-DFIX -DEARLY);;
 event) ;;
 *) exit 2;;
esac
top=live
if [[ $bench = replay ]];then top=shell;fi
if [[ $v == old ]];then v=v0;fi
o="$d/$v$n"
iverilog -g2012 "${defs[@]}" -s tb -Ptb.N="$n" -o "$o.sim" "$src"/{tile,core}.sv "$a/$top.sv" "$a/$bench.sv"
timeout 420 vvp "$o.sim" +data="$d/$input$n" +limit="${4:-100000}" >"$o.log" || { tail "$o.log";exit 1; }
grep '^PASS' "$o.log"
