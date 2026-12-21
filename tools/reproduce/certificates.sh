source tools/reproduce/env.sh
d=$(mktemp -d "$W/verify.XXXXXX")
p=$N/rtl.C9aJm6xF/replay.NLiOZzdw
(cd "$p/..";sha256sum -c hashes)
(cd "$p";grep -E '^[a-f0-9]{64}  ' "$OLD/NER-06/results/proof.log"|sha256sum -c -)
test "$(git -C "$p/drat" rev-parse HEAD)" = 2e3b2dc0ecf938addbd779d42877b6ed69d9a985
git -C "$p/drat" show HEAD:drat-trim.c >"$d/trim.c"
gcc -O2 "$d/trim.c" -o "$d/trim"
g++ -Wall -O3 -std=c++20 verification/rtl/prefix/schedule.cpp -o "$d/check"
cd "$d"
./check "$p/../full.aag" "$R/algorithms/programs/current/golden" "$R/verification/rtl/prefix/add.aag" ripple
for f in *.cnf;do cmp "$f" "$p/$f";done
for f in col{1..6}.cnf;do cmp "$f" col0.cnf;done
for f in result col0; do
 sha256sum "$f.cnf" "$p/$f.drat"
 ./trim "$f.cnf" "$p/$f.drat" > "$f.log"
 grep 's VERIFIED' "$f.log"
done
echo 'PASS regenerated formulas, output and seven column obligations against retained AIG'
