set -eu
source ../NER-05/env.sh
for n in result steps;do
  code=0
  /usr/bin/time -v timeout 180 cadical "$1/$n.cnf" >"results/$n.sat" 2>&1 || code=$?
  echo "$n $code"
done
