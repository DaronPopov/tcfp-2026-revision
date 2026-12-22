set -eu
ulimit -v 25165824
src=$PWD/hardware/p03
mkdir "$2"
cd "$2"
/usr/bin/time -v -o usage timeout 420 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$src/retime.tcl" -tclargs "$1/routed.dcp" >console 2>&1
