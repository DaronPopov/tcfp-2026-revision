set -eu
unit=$(awk 'NR==1{gsub(/;$/, "",$4); print $4}' "$1")
[[ $unit == run-*.scope ]]
group=$(systemctl --user show "$unit" -p ControlGroup --value)
[[ $group == */"$unit" ]]
cd "/sys/fs/cgroup$group"
echo "utc bytes peak events"
while test -r memory.current;do
 printf '%s %s %s ' "$(date -u +%T)" "$(cat memory.current)" "$(cat memory.peak)"
 xargs <memory.events
 sleep 1
done
