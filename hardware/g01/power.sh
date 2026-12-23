set -euo pipefail
ulimit -v 25165824
ulimit -c 0
root=$(realpath "$1")
drivers=$root/drivers
shift
mkdir -p "$root/power"
for profile;do
 for alg in event early;do
   name=$alg$profile
   d=$root/routes/$name
   (cd "$d";sha256sum --quiet -c build.sha256 mapped.sha256;grep -q ',MET,' result.csv)
   for kind in net timed;do
     test "$(df --output=avail -B1 "$root"|tail -1)" -gt 11811160064
     x=$root/main/$name$kind
     cmp "$root/profiles/$profile/verified" "$x/graph.hash"
     python3 "$drivers/validate.py" "$x"
     echo "$x" "$(date -u)"
     z=$root/power/$name$kind
     mkdir "$z"
     (cd "$z"; /usr/bin/time -v -o usage timeout 1800 /opt/2025.2/Vivado/bin/vivado -mode batch -source "$drivers/power.tcl" -tclargs "$d/routed.dcp" "$x" "$kind" >console 2>&1)
   done
 done
done
