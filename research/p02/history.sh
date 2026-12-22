set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
d=$(mktemp -d)
p=260700d2872b9b695757ce855c440fea7ee549a0
a=4f8f3934089965f770c0148dd8d5ea31b3321deb
git merge-base --is-ancestor "$a" "$p"
git merge-base --is-ancestor "$p" HEAD
for h in "$p" "$a";do
 mkdir "$d/$h"
 git archive "$h" |tar -x -C "$d/$h"
done
git ls-tree -r -z --name-only "$p" |while IFS= read -r -d '' f;do
 if [[ ! -L "$d/$p/$f" ]]; then printf '%s\0' "$f";fi
done |(cd "$d/$p";xargs -0 sha256sum) >"$d/list"
grep -q "$(sha256sum "$d/list"|cut -d' ' -f1)" research/p02/plan.md
test "$(readlink "$d/$p/TCFP-H05-resume/C/profiles")" = ../../TCFP-H05/C/profiles
(cd "$d/$p"; sha256sum --quiet -c manifests/p01.sha256 research/p01/closure.sha256)
(cd "$d/$a"; sha256sum --quiet -c manifests/{dynamic,spatial}.sha256)
bash research/dynamic/history.sh
