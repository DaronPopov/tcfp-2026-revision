set -euo pipefail
base=bf98d14f891c76e5089cfc04ea4c6229cbc280c1
test "$(git rev-parse "$base^")" = 9283382b274662e10e667b5672068ec76ff0edd7
test "$(git rev-parse "$base^^")" = 49b2cb3145b8a6f3d36d904d661e3a3545481e05
d=$(mktemp -d)
git archive "$base"|tar -x -C "$d"
(cd "$d"; sha256sum --quiet -c manifests/{movement,spatial}.sha256; python3 -B research/retention/links.py)
bash research/movement/history.sh
