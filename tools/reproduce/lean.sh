source tools/reproduce/env.sh
d=$(mktemp -d "$W/proof.XXXXXX")
echo "$d" >"$W/current"
lean --version; lake --version
if ! test -d "$W/packages";then cp -a --reflink=auto "$N/project/.lake/packages" "$W/packages";fi
for n in 05 06; do
 src=$OLD/NER-$n/TCFPFormal
 if [[ $n = 06 ]];then src=$R/formal/TCFPFormal;fi
 mkdir -p "$d/$n/.lake"
 cp "$src"/* "$d/$n/"
 ln -s "$W/packages" "$d/$n/.lake/packages"
 (cd "$d/$n"
  cp lake-manifest.json lock.json
  lake build
  cmp lock.json lake-manifest.json
  if [[ $n = 06 ]];then
   cp "$OLD/NER-06/results/lean.in" .
   lake env lean -o .lake/build/lib/lean/Execute.olean Execute.lean
   cmp lean.out "$OLD/NER-06/results/words"
   cp "$OLD/NER-06/results/Audit.lean" .
   lake env lean Audit.lean > audit.log
   cmp audit.log "$OLD/NER-06/results/axioms.log"
   cd "$R/formal"
   python3 "$R"/verification/differential/prefix/audit.py "$d/06/audit.log" > "$R"/results/r01-axioms.txt
   cmp "$R"/results/r01-axioms.txt "$OLD/NER-06/results/axioms.txt"
  else
   mkdir -p ../results; ln -s 05 ../TCFPFormal
   /usr/bin/time -v lake env lean TCFPFormal.lean > ../results/clean.log 2>&1
   cd ..
   python3 "$OLD/NER-05/audit.py" > "$R/results/legacy-axioms.txt"
   cmp "$R/results/legacy-axioms.txt" "$OLD/NER-05/results/axioms.txt"
  fi)
 echo "PASS NER-$n build and audit"
done
