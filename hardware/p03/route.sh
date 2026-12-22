set -euo pipefail
test "$(df -BG --output=avail "$PWD"|tail -1|tr -dc '0-9')" -ge 12
src=$PWD/hardware/p03
ulimit -v 25165824
mkdir "$1"
cd "$1"
sha256sum "$src"/*.sv "$src"/route.tcl > build.sha256
/usr/bin/time -v -o usage timeout 900 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$src/route.tcl" -tclargs "$2" "$3" "$4" >console 2>&1
