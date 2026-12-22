set -eu
ulimit -v 25165824
export PATH=/opt/2025.2/Vivado/bin:$PATH
src=$PWD/hardware/p03
dir=$1
n=$2
type=$3
bench=live_test
mode=()
data=live
case $5 in
 binary) bench=binary_test;data=v;;
 sweep|early) mode=(-d FIX);;
 event) ;;
 *) exit 1;;
esac
mkdir "$dir/$type"
cd "$dir/$type"
cp "../$type.v" .
lib=unisims_ver
if [[ $type = timed ]];then cp ../timed.sdf .;lib=simprims_ver;fi
xvlog "$type.v" /opt/2025.2/Vivado/data/verilog/src/glbl.v
xvlog -sv -d NET "${mode[@]}" "$src/$bench.sv"
xelab -mt 2 -L "$lib" -generic_top N="$n" tb glbl -s pilot
xsim pilot -testplusarg data="$4/$data$n" -testplusarg limit="${6:-1452}" -runall
grep '^PASS' xsim.log
