source tools/reproduce/env.sh
d=$(mktemp -d "$W/extra.XXXXXX")
p=$N/rtl.C9aJm6xF
r=$p/other.EOu9yBkA
git -C "$p/replay.NLiOZzdw/drat" show 2e3b2dc0ecf938addbd779d42877b6ed69d9a985:drat-trim.c > "$d/trim.c"
gcc -O2 "$d/trim.c" -o "$d/trim"
cp -r algorithms/studies "$d/algorithms"
cp -r verification/rtl/prefix "$d/verification"
cd "$d"; g++ -O3 -std=c++20 algorithms/other.cpp -o check
for name in broadcast row; do
 mkdir "$d/$name";cd "$d/$name"
 ../check "$p/full.aag" "$R/algorithms/programs/current/$name" "$name"
 cmp result.cnf "$r/$name/result.cnf"
 for f in result.cnf proof.drat;do
  grep -F "$(sha256sum "$r/$name/$f"|cut -d' ' -f1)  $f" "$OLD/NER-06/results/extra.log"
 done
 ../trim result.cnf "$r/$name/proof.drat" >trim.log
 grep 's VERIFIED' trim.log
done
