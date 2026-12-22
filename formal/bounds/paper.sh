set -euo pipefail
export PAPERS=TR-013.tex
for i in 1 2; do
 log=$(mktemp)
 bash tools/documentation/papers.sh | tee "$log"
 dir=$(head -1 "$log")
 if [[ $i == 1 ]]; then first=$dir; fi
done
cmp "$first/TR-013.pdf" "$dir/TR-013.pdf"
cp "$dir/TR-013.pdf" docs/pdf/
