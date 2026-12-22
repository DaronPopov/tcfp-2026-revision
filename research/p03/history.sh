set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
p=03d7f0af6cf028b77163665ac50067119d307272
git merge-base --is-ancestor "$p" HEAD
d=$(mktemp -d)
git archive "$p" | tar -x -C "$d"
git ls-tree -rz --name-only "$p" |while IFS= read -r -d '' f;do
 if [[ ! -L "$d/$f" ]];then printf '%s\0' "$f";fi
done |(cd "$d";xargs -0 sha256sum) >"$d/list"
test "$(wc -l <"$d/list")" = 2690
grep -q "$(sha256sum "$d/list"|cut -d' ' -f1)" research/p03/plan.md
test "$(readlink "$d/TCFP-H05-resume/C/profiles")" = ../../TCFP-H05/C/profiles
(cd "$d";sha256sum --quiet -c manifests/p02.sha256 research/p02/closure.sha256;python3 hardware/p02/audit.py)
bash research/p02/history.sh
