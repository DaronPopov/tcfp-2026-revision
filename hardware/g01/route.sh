set -euo pipefail
ulimit -v 25165824
ulimit -c 0
export PATH=/opt/2025.2/Vivado/bin:$PATH
home=$PWD
root=$(realpath "$1")
shift
mkdir -p "$root/routes"
for profile;do
 n=${profile: -1}
 case $n in
  2) period=20;;
  7) period=11.765;;
  *) exit 2;;
 esac
 src="$root/profiles/$profile"
 (cd "$src";sha256sum --quiet -c source.sha256; test "$(cat verified)" = "$(sha256sum graph.json|cut -d' ' -f1)")
 for alg in event early;do
   test "$(df --output=avail -B1 "$root"|tail -1)" -gt 11811160064
   name=$alg$profile
   echo "$name" "$(date -u)"
   d=$root/routes/$name
   mkdir "$d"
   (
     cd "$d"
     cp "$src"/{core.sv,ports.svh,live.sv,graph.json} .
     cp "$home/hardware/g01/route.tcl" .
     sha256sum core.sv ports.svh live.sv graph.json route.tcl > build.sha256
     /usr/bin/time -v -o usage timeout 900 vivado -mode batch -source route.tcl -tclargs "$n" "$alg" "$period" >console 2>&1
     sha256sum actual.xdc routed.dcp net.v timed.v timed.sdf > mapped.sha256
   )
   python3 hardware/p03/timing.py "$root/routes" "$name"
   cp "$root/routes/timing.csv" "$d/result.csv"
   tail -1 "$d/result.csv"
 done
done
