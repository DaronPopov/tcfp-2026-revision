set -eu
tcl=$PWD/hardware/p01/internal.tcl
cd "$1"
ulimit -v 25165824
timeout 120 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$tcl" >internal.log 2>&1
