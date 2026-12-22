set -euo pipefail
base=b65d0d2d1eaaf0e9b9eb067a2c4ec05ee5bafab4
test "$(git rev-parse "$base^{tree}")" = edc673ecf01e1d44549d6da876ed8ab1c9252298
d=$(mktemp -d)
git archive "$base" | tar -x -C "$d"
git ls-tree -rz --name-only "$base" | while IFS= read -r -d '' f;do
    if [[ ! -L "$d/$f" ]]; then printf '%s\0' "$f"; fi
done | (cd "$d"; xargs -0 sha256sum) >"$d/list"
grep -q "$(sha256sum "$d/list" | cut -d' ' -f1)" research/bounds/protected.txt
test "$(readlink "$d/TCFP-H05-resume/C/profiles")" = ../../TCFP-H05/C/profiles
(cd "$d";sha256sum --quiet -c manifests/{moments,spatial}.sha256; python3 -B research/retention/links.py)
bash research/moments/history.sh
