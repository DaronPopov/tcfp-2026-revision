set -euo pipefail
base=49b2cb3145b8a6f3d36d904d661e3a3545481e05
test "$(git rev-parse "$base^")" = c5cc078b80452f02b82992c871fc71fb4d143616
d=$(mktemp -d)
git archive "$base" |tar -x -C "$d"
(cd "$d"; sha256sum --quiet -c manifests/{reuse,spatial}.sha256; python3 -B research/retention/links.py)
bash research/reuse/baseline.sh
