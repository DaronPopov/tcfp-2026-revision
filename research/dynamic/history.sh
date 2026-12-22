set -euo pipefail
base=0dc6a3f06f1548ac92910b87a2410d0961bfec80
test "$(git rev-parse "$base^{tree}")" = fd0c2db86f0eb63ce08e95c6c008eafa6a01612f
d=$(mktemp -d)
git archive "$base" | tar -x -C "$d"
git ls-tree -rz --name-only "$base" | while IFS= read -r -d '' f;do
    if [[ ! -L "$d/$f" ]]; then printf '%s\0' "$f"; fi
done | (cd "$d"; xargs -0 sha256sum) >"$d/list"
grep -q "$(sha256sum "$d/list" | cut -d' ' -f1)" research/dynamic/protected.txt
test "$(readlink "$d/TCFP-H05-resume/C/profiles")" = ../../TCFP-H05/C/profiles
(cd "$d";sha256sum --quiet -c manifests/{bounds,spatial}.sha256; python3 -B research/retention/links.py)
bash research/bounds/history.sh
