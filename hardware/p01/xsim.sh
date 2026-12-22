set -eu
src=$PWD/hardware/p01
export PATH=/opt/2025.2/Vivado/bin:$PATH
cd "$1"
xvlog net.v /opt/2025.2/Vivado/data/verilog/src/glbl.v
xvlog -sv -d NET "$src/test.sv"
xelab -mt 2 -L unisims_ver -generic_top N="$2" tb glbl -s pilot_sim
xsim pilot_sim -testplusarg data="$3/v$2" -runall
grep '^PASS' xsim.log
