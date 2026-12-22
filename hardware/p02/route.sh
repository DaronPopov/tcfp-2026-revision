set -eu
src=$PWD/hardware/p02
mkdir "$1"
cd "$1"
ulimit -v 25165824
/usr/bin/time -v -o usage timeout 900 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$src/route.tcl" -tclargs "$2" "$3" "$4" >console 2>&1
