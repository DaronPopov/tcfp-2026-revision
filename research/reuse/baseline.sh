set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
base=a1a579b1706ea24da77a3a01c4d69e9df93b2bc7
alg=13f0b99487bfe459ebe43c913b710979acfe52f7
org=c5cc078b80452f02b82992c871fc71fb4d143616
test "$(git rev-parse "$org^")" = "$alg"
test "$(git rev-parse "$alg^")" = "$base"
d=$(mktemp -d)
git archive "$org" |tar -x -C "$d"
(
 cd "$d"
 sha256sum --quiet -c manifests/{navigation,spatial}.sha256
 python3 research/retention/links.py
 python3 algorithms/spatial/records.py
)
bash research/retention/baseline.sh
