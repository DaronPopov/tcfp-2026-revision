set -euo pipefail
python3 tools/reproduce/integrity.py > results/final-integrity.log
cmp results/integrity.log results/final-integrity.log
python3 tools/reproduce/freeze.py >results/final-freeze.log
tail -1 results/final-freeze.log
