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
cp formal/bounds/Bounds.lean "$d/"
cp formal/dynamic/Dynamic.lean "$d/"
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
lake env lean -o .lake/build/lib/lean/Moments.olean Moments.lean >prior6
cmp prior6 "$root/research/moments/axioms.txt"
if grep -Ew 'sorry|admit|axiom|native_decide' Bounds.lean; then exit 1; fi
lake env lean -o .lake/build/lib/lean/Bounds.olean Bounds.lean >prior7
cmp prior7 "$root/research/bounds/axioms.txt"
if grep -Ew 'sorry|admit|axiom|native_decide' Dynamic.lean; then exit 1; fi
lake env lean Dynamic.lean
