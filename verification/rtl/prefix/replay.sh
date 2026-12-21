set -euo pipefail
root=$PWD
export PATH="$HOME/oss-cad-suite/bin:$PATH"
d=$1
(cd "$d"; sha256sum --quiet -c hashes)
run=$(mktemp -d "$d/replay.XXXXXXXX")
echo "$run"
g++ -Wall -O3 -std=c++20 verification/schedule.cpp -o "$run/check"
cd "$run"
./check "$d/full.aag" "$root/fixtures/golden" "$root/verification/add.aag" ripple
sha256sum *.cnf
git init -q drat
rev=2e3b2dc0ecf938addbd779d42877b6ed69d9a985
git -C drat fetch -q --depth=1 https://github.com/marijnheule/drat-trim "$rev"
git -C drat checkout -q --detach "$rev"
test "$(git -C drat rev-parse HEAD)" = "$rev"
gcc -O2 drat/drat-trim.c -o trim
for name in result col{0..6}; do
  if [[ $name == col[1-6] ]] && cmp -s col0.cnf "$name.cnf"; then
    echo "$name identical to verified col0"
    continue
  fi
  echo "Checking $name"
  status=0
  timeout 180 cadical "$name.cnf" "$name.drat" >"$name.solve" || status=$?
  test "$status" = 20
  grep '^s UNSATISFIABLE' "$name.solve"
  timeout 180 ./trim "$name.cnf" "$name.drat" >"$name.trim"
  grep 's VERIFIED' "$name.trim"
  sha256sum "$name.drat"
done
echo "PASS schedule, output and seven columns"
