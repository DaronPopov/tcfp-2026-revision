set -euo pipefail
ulimit -v 25165824
export PATH=/opt/2025.2/Vivado/bin:$PATH
# output, profile dir, side, algorithm, net/timed/rtl, batch, raw directory
root=$PWD
mkdir "$1"
cd "$1"
exec >log 2>&1
trap 'echo status=$?' EXIT
out=$PWD; (cd "$root"; python3 hardware/p04/window.py "$3" "$4" "$6" "$7" "$out")
defs=()
if [[ $4 != event ]];then defs=(-d FIX);fi
if [[ $4 == early ]];then defs+=(-d EARLY);fi
lib=unisims_ver
if [[ $5 == rtl ]]; then
 xvlog -sv "${defs[@]}" "$root"/hardware/p03/{tile,core,live}.sv
else
 defs+=(-d NET)
 if [[ $5 == timed ]];then cp "$2/timed.sdf" .;lib=simprims_ver;fi
 xvlog "$2/$5.v" /opt/2025.2/Vivado/data/verilog/src/glbl.v
fi
xvlog -sv "${defs[@]}" bench.sv
g=glbl
if [[ $5 == rtl ]];then g=;fi
times=()
if [[ $5 == rtl ]];then times=(-timescale 1ns/1ps);fi
xelab "${times[@]}" -debug typical -mt 2 -L "$lib" tb $g -s trace
xsim trace -tclbatch capture.tcl
grep '^PASS' xsim.log
test "$(grep -c '^OK ' xsim.log)" = "$(wc -l <jobs)"
