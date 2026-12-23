set -euo pipefail
ulimit -v 25165824
ulimit -c 0
root=$(realpath "$1")
export drivers=$root/drivers
shift
mkdir -p "$root/main"
for profile;do
 n=${profile: -1}
 src=$root/profiles/$profile
 (cd "$src";sha256sum --quiet -c source.sha256; test "$(cat verified)" = "$(sha256sum graph.json|cut -d' ' -f1)")
 for alg in event early;do
   name=$alg$profile
   d=$root/routes/$name
   (cd "$d";sha256sum --quiet -c build.sha256 mapped.sha256; cmp graph.json "$src/graph.json";grep -q ',MET,' result.csv)
   for kind in net timed;do
     test "$(df --output=avail -B1 "$root"|tail -1)" -gt 11811160064
     x=$root/main/$name$kind
     echo "$x" "$(date -u)"
     batch=full
     if [[ $kind == timed ]];then batch=timed;fi
     /usr/bin/time -v -o "$x.usage" timeout 600 bash "$drivers/sim.sh" "$x" "$d" "$n" "$alg" "$kind" "$batch" "$src/$alg"
     python3 "$drivers/validate.py" "$x"
     cp "$src/verified" "$x/graph.hash"
     wc -l "$x/index.csv"
   done
 done
done
