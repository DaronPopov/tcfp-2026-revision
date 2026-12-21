set -euo pipefail
root=$PWD
export PATH="$HOME/oss-cad-suite/bin:$PATH"
d=$1
(cd "$d"; sha256sum -c hashes)
run=$(mktemp -d "$d/other.XXXXXXXX")
echo "$run"
g++ -O3 -std=c++20 algorithms/other.cpp -o "$run/check"
for name in broadcast row;do
 mkdir "$run/$name"
 cd "$run/$name"
 ../check "$d/full.aag" "$root/fixtures/$name" "$name"
 sha256sum result.cnf
 status=0
 timeout 180 cadical result.cnf proof.drat >solve.log || status=$?
 test "$status" = 20
 grep '^s UNSATISFIABLE' solve.log
 timeout 180 "$2/trim" result.cnf proof.drat >trim.log
 grep 's VERIFIED' trim.log
 sha256sum proof.drat
done
