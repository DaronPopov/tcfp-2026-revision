set -eu
root=$PWD
d=$(mktemp -d)
echo "Lean build $d" >&2
cp formal/TCFPFormal/* "$d/"
mkdir "$d/.lake"
ln -s "${PACKAGES:-$HOME/.cache/tcfp-r01/packages}" "$d/.lake/packages"
cd "$d"
lake build >&2
cmp lake-manifest.json "$root/formal/TCFPFormal/lake-manifest.json"
cp "$root/formal/spatial/Spatial.lean" .
if grep -Ew 'sorry|admit|axiom|native_decide' Spatial.lean; then exit 1; fi
lake env lean Spatial.lean
