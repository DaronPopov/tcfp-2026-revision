# Run via bounded.sh. One clocked serial transaction, one checkpoint at a time.
set -euo pipefail
unset DISPLAY WAYLAND_DISPLAY
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1
export PATH=/opt/2025.2/Vivado/bin:/usr/bin
root=$PWD
checkpoint=$(realpath "$1")
case "$2" in
 synth|routed) mode=func ;;
 corners) mode=timing ;;
 *) exit 2 ;;
esac
d=$(mktemp -d "$NER_WORK/$2.XXXXXXXX")
echo "$d"
sha256sum "$checkpoint"
cp fixtures/golden "$d/stim"
awk '/^T /{print $3} /^E /{exit}' results/gold.trace >"$d/reply"
test "$(wc -l <"$d/reply")" = 792
cd "$d"
vivado -mode batch -source "$root/vivado/export.tcl" -tclargs "$checkpoint" "$mode"
xvlog device.v /opt/2025.2/Vivado/data/verilog/src/glbl.v
opts=()
runargs=(-tclbatch "$root/vivado/progress.tcl")
marker='SERIAL PASS 792'
if [[ ${3:-full} == smoke ]];then
 opts=(-d NER_RX_SMOKE)
 runargs=(-runall)
 marker='RX SMOKE PASS 2'
fi
xvlog -sv "${opts[@]}" "$root/vivado/serial.sv"
simulate(){
 local name=$1
 shift
 /usr/bin/time -v timeout -k 10 1200 xelab --O0 --stats -mt 2 serial06 glbl -L unisims_ver -L secureip "$@" -s "$name"
 /usr/bin/time -v timeout -k 10 300 xsim "$name" "${runargs[@]}" | tee "$name.out"
 grep -F "$marker" "$name.out"
}
if [[ $mode == timing ]];then
 sha256sum device.v *.sdf
 rc=0
 for corner in slow fast;do
   flag=-sdfmax
   if [[ $corner == fast ]];then flag=-sdfmin;fi
   echo "Starting $corner $flag"
   set +e
   (set -e; simulate "$corner" -L simprims_ver "$flag" "/serial06/dut=$corner.sdf" -transport_int_delays -pulse_r 0 -pulse_int_r 0)
   status=$?
   set -e
   if ((status));then rc=$status;fi
 done
 exit "$rc"
else
 sha256sum device.v
 simulate "$2"
fi
