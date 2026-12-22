set -euo pipefail
ulimit -v 25165824
export PATH=/opt/2025.2/Vivado/bin:$PATH
src=$PWD/hardware/p04
b=$1 d=$2
shift 2
for tag in "$@";do
 kind=${tag#*[27]}
 route=${tag%$kind}
 dir=$d/$route
 if [[ $route == early2 ]];then dir=$b/early2;fi
 input=$b/main/$tag
 if [[ $kind == repeat ]];then
  input=$b/main/${route}net
  dir=$d/repeat7
  if [[ $route == early7 ]];then dir=$b/earlyRepeat7;fi
  cmp <(tail -n+8 $dir/net.v) <(tail -n+8 $d/$route/net.v)
 fi
 echo "$tag"
 python3 "$src/validate.py" "$input"
 output=$b/power/${PREFIX:-}$tag
 mkdir -p "$b/power"
 mkdir "$output"
 (cd "$output"; /usr/bin/time -v -o usage timeout 1200 vivado -mode batch -source "$src/power.tcl" -tclargs "$dir/routed.dcp" "$input" "$kind" >console 2>&1)
done
