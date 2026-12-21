set -eu
source ../NER-05/env.sh
d=$(mktemp -d)
echo "$d"
git clone -q --depth=1 https://github.com/marijnheule/drat-trim "$d/drat"
git -C "$d/drat" rev-parse HEAD
gcc -O2 "$d/drat/drat-trim.c" -o "$d/trim"
cp "$1/result.cnf" "$d"
status=0
/usr/bin/time -v timeout 180 cadical "$d/result.cnf" "$d/proof.drat" || status=$?
test "$status" = 20
sha256sum "$d"/{result.cnf,proof.drat}
/usr/bin/time -v timeout 300 "$d/trim" "$d/result.cnf" "$d/proof.drat"
