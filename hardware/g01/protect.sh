set -euo pipefail
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
p=0075d0218687a364893bc777899c58214a777f3d
git merge-base --is-ancestor "$p" HEAD
d=$(mktemp -d)
git archive "$p" |tar -x -C "$d"
git ls-tree -rz --name-only "$p" | grep -zv '^TCFP-H05-resume/C/profiles$' | (cd "$d"; xargs -0 sha256sum) >"$d/inventory"
test "$(wc -l <"$d/inventory")" = 2988
test "$(sha256sum "$d/inventory"|cut -d' ' -f1)" = cd9a56f2cdad5f086f482234dd941044800706d3277c8e784b3cb123f46e9874
test "$(readlink TCFP-H05-resume/C/profiles)" = ../../TCFP-H05/C/profiles
(cd "$d";sha256sum --quiet -c manifests/p04.sha256 research/p03/closure.sha256)
# Only current reader navigation is mutable. Check those originals in the archive.
grep -Ev '  (STATUS.md|ROADMAP.md|docs/README.md|research/README.md|README.md)$' "$d/inventory" |sha256sum --quiet -c -
prev=
while read -r rev;do
 git cat-file -e "$rev^{commit}"
 if [[ -n $prev ]];then git merge-base --is-ancestor "$prev" "$rev";fi
 echo "$rev $(git rev-parse "$rev^{tree}")"
 prev=$rev
done < <(git log --format=%H "$p" -- manifests |tac)
(cd "$HOME/.cache/tcfp-p03/verified";sha256sum --quiet -c "$d/research/p04/p03.sha256")
(cd "$HOME/.cache/tcfp-p04";sha256sum --quiet -c "$d/research/p04/external.sha256")
python3 tools/reproduce/integrity.py
python3 tools/r02/history.py
python3 hardware/g01/anchors.py |cmp - research/g01/anchors.txt
echo 'PASS protected inventory, prior NER and H deliveries with documented gaps, P03 and P04 archives'
