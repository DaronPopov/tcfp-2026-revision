set -eu
root=$PWD
d=$(mktemp -d)
echo "Lean directory $d" >&2
cp formal/TCFPFormal/* "$d/"
mkdir "$d/.lake"
ln -s "${PACKAGES:-$HOME/.cache/tcfp-r01/packages}" "$d/.lake/packages"
cp formal/spatial/Spatial.lean formal/reuse/Repair.lean "$d/"
cd "$d"
lake build >&2
cmp lake-manifest.json "$root/formal/TCFPFormal/lake-manifest.json"
lake env lean -o .lake/build/lib/lean/Spatial.olean Spatial.lean > spatial.txt
cmp spatial.txt "$root/research/spatial/axioms.txt"
if grep -Ew 'sorry|admit|axiom|native_decide' Repair.lean; then exit 1; fi
lake env lean Repair.lean > repair.txt
cmp repair.txt "$root/research/reuse/axioms.txt"
cat repair.txt
