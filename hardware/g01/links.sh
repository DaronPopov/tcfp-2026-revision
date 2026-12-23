set -euo pipefail
ulimit -v 25165824
root=$(realpath "$1")
tcl=$PWD/hardware/g01/links.tcl
mkdir "$root/detail"
cd "$root/detail"
dirs=()
for d in "$root"/routes/*[27]; do
 (cd "$d"; sha256sum --quiet -c build.sha256 mapped.sha256)
 dirs+=("$d")
done
/usr/bin/time -v -o usage timeout 1800 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$tcl" -tclargs "${dirs[@]}" >console 2>&1
