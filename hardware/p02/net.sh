set -eu
ulimit -v 25165824
export PATH=/opt/2025.2/Vivado/bin:$PATH
src=$PWD/hardware/p02
dir=$1
n=$2
type=$3
mkdir "$dir/$type"
cp "$dir/$type.v" "$dir/$type/"
cd "$dir/$type"
lib=unisims_ver
if [[ $type = timed ]];then
 cp ../timed.sdf .
 lib=simprims_ver
fi
xvlog "$type.v" /opt/2025.2/Vivado/data/verilog/src/glbl.v
xvlog -sv -d NET -d "${5:-B2}" "$src/test.sv"
xelab -mt 2 -L "$lib" -generic_top N="$n" tb glbl -s pilot_sim
xsim pilot_sim -testplusarg data="$4/v$n" -runall
grep '^PASS' xsim.log
