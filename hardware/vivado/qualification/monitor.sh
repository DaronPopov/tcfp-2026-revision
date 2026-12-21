set -eu
label=$1
shift
log=results/$label
bash bounded.sh "$@" >"$log.log" 2>&1 & job=$!
sleep 1
bash tests/observe.sh "$log.log" >"$log.memory" & obs=$!
status=0
wait "$job" || status=$?
wait "$obs" || true
scope=$(awk 'NR==1{gsub(/;$/, "",$4); print $4}' "$log.log")
journalctl --user -u "$scope" -n 4 --no-pager >"$log.scope"
tail -5 "$log.log"
exit "$status"
