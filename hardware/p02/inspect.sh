set -eu
src=$PWD/hardware/p02
ulimit -v 25165824
cd "$1"
timeout 300 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$src/paths.tcl" -tclargs "$PWD/routed.dcp" >inspect.log 2>&1
