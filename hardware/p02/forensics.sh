set -eu
ulimit -v 25165824
s=$PWD/hardware/p02/paths.tcl
for n in 2 7;do
 f=$PWD/research/p01/route$n/raw.sha256
 (cd "$1/b$n"; sha256sum --quiet -c "$f")
 mkdir "$2/old$n"
 (cd "$2/old$n"; timeout 180 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$s" -tclargs "$1/b$n/routed.dcp" >console 2>&1)
done
