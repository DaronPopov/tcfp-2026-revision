set -eu
d=$(mktemp -d)
echo "$d"
g++ -Wall -O3 -std=c++20 verification/schedule.cpp -o "$d/check"
root=$PWD
cd "$d"
/usr/bin/time -v timeout 420 ./check "$1/full.aag" "$root/fixtures/golden" "$root/verification/add.aag" "${@:2}"
