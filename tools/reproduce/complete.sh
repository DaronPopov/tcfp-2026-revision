set -euo pipefail
bash tools/reproduce/extra.sh > results/extra.log 2>&1
bash tools/reproduce/post.sh
