set -eu
src=$PWD/hardware/p02
ulimit -v 25165824
mkdir "$2"
cd "$2"
/usr/bin/time -v -o usage timeout 400 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$src/alternate.tcl" -tclargs "$1/routed.dcp" "$3" >console 2>&1
