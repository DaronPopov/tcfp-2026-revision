set -euo pipefail
s=b232d237e1b91bff5f3b30d375a5af0d5946829a
git merge-base --is-ancestor "$s" HEAD
t=$(mktemp -d)
git archive "$s"|tar -x -C "$t"
git ls-tree -rz --name-only "$s" |while IFS= read -r -d '' f;do
 if [[ ! -L "$t/$f" ]];then printf '%s\0' "$f";fi
done |(cd "$t";xargs -0 sha256sum) >"$t/list"
test "$(wc -l <"$t/list")" = 2943
grep -q "$(sha256sum "$t/list"|cut -d' ' -f1)" research/p04/plan.md
test "$(readlink "$t/TCFP-H05-resume/C/profiles")" = ../../TCFP-H05/C/profiles
(cd "$t";sha256sum --quiet -c manifests/p03.sha256 research/p03/closure.sha256)
bash research/p03/history.sh
