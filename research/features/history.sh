set -euo pipefail
base=7128014fb0f5187bdfbe82fc4130f78129e15ba7
test "$(git rev-parse "$base^")" = e62ca7f01b84b9ce89aa67d9ba0c73d133bcdf79
test "$(git rev-parse "$base^^")" = bf98d14f891c76e5089cfc04ea4c6229cbc280c1
d=$(mktemp -d)
git archive "$base" | tar -x -C "$d"
(cd "$d"; sha256sum --quiet -c manifests/{resident,spatial}.sha256; python3 -B research/retention/links.py)
bash research/resident/history.sh
