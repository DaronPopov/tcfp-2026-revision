set -eu
source ../NER-05/env.sh
bash verification/run.sh "$1" ripple >results/split.log 2>&1
d=$(head -1 results/split.log)
cmp "$d/result.cnf" "$2/result.cnf"
cmp "$d/steps.cnf" "$2/steps.cnf"
for c in {0..6}; do
 (status=0; /usr/bin/time -v timeout 150 cadical "$d/col$c.cnf" >"results/col$c.log" 2>&1 || status=$?; echo "$c $status") &
 if ((c%3==2));then wait;fi
done
wait
