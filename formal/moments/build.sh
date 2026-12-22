set -euo pipefail
root=$PWD
source tools/reproduce/env.sh
log=$(mktemp)
bash formal/reuse/build.sh > "$log" 2>"$log.err" || { tail "$log.err"; exit 1; }
cmp "$log" research/reuse/axioms.txt
d=$(head -1 "$log.err" |cut -d' ' -f3)
cp formal/composition/Pipeline.lean "$d/"
cp formal/features/Screen.lean "$d/"
cp formal/moments/Moments.lean "$d/"
cd "$d"
lake env lean -o .lake/build/lib/lean/Repair.olean Repair.lean >old
cmp old repair.txt
if grep -Ew 'sorry|admit|axiom|native_decide' Pipeline.lean; then exit 1; fi
lake env lean -o .lake/build/lib/lean/Pipeline.olean Pipeline.lean >previous
cmp previous "$root/research/resident/axioms.txt"
if grep -Ew 'sorry|admit|axiom|native_decide' Screen.lean; then exit 1; fi
lake env lean -o .lake/build/lib/lean/Screen.olean Screen.lean >prior
cmp prior "$root/research/features/axioms.txt"
if grep -Ew 'sorry|admit|axiom|native_decide' Moments.lean; then exit 1; fi
lake env lean Moments.lean
