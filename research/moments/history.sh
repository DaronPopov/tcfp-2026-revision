set -euo pipefail
base=1f8af342a14c34b398a231f41750ab931da905e3
test "$(git rev-parse "$base^")" = bf538ea95c38267b8aaf1394b0ba60f1f3a5186e
test "$(git rev-parse "$base^^")" = 2cc393d1707f5e29c05af35b19e98ffa9cb46ab4
d=$(mktemp -d)
git archive "$base" | tar -x -C "$d"
(cd "$d"; sha256sum --quiet -c manifests/{features,spatial}.sha256; python3 -B research/retention/links.py)
bash research/features/history.sh
