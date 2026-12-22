set -eu
root=$PWD
d=$(mktemp -d)
cp formal/TCFPFormal/* "$d/"
mkdir "$d/.lake"
ln -s "${PACKAGES:-$HOME/.cache/tcfp-r01/packages}" "$d/.lake/packages"
cd "$d"
lake build >&2
for f in "$root"/TCFP-H*/{formal,C/formal}/*.lean; do
 test -f "$f" || continue
 echo "${f#$root/}"
 sed '/^#print axioms/d' "$f" > Check.lean
 awk '/^namespace /{ns=$2 "."} /^theorem /{print "#print axioms " ns $2}' "$f" >>Check.lean
 lake env lean Check.lean
done
