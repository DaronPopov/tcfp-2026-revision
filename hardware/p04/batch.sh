set -euo pipefail
b=$1 d=$2
shift 2
for j in "$@";do
 alg=${j%[27]*}
 variant=${j#$alg}
 n=${variant:0:1}
 sim=${variant:1}
 dir=$d/$alg$n
 if [[ $alg$n = early2 ]];then dir=$b/early2;fi
 case $sim in
 net) batch=full;;
 timed) batch=timed;;
 rtl) batch=short;;
 esac
 if [[ $alg == sweep ]];then batch=short;fi
 test "$(df -BG --output=avail .|tail -1|tr -dc '0-9')" -gt 10
 echo "$j"
 /usr/bin/time -v -o "$b/$j.usage" timeout 600 bash hardware/p04/sim.sh "$b/$j" "$dir" "$n" "$alg" "$sim" "$batch" "$b/raw"
done
