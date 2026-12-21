set -eu
source ../NER-05/env.sh
root=$PWD
d=$(mktemp -d)
echo "$d"
g++ -O3 -std=c++20 algorithms/other.cpp -o "$d/check"
cd "$d"
/usr/bin/time -v timeout 100 ./check "$1/full.aag" "$root/fixtures/$2" "$2"
status=0
timeout 150 cadical result.cnf || status=$?
test "$status" = 20
