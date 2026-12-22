set -euo pipefail
export PAPERS=TR-007.tex
for i in 1 2; do
 log=$(mktemp)
 bash tools/documentation/papers.sh | tee "$log"
 dir=$(head -1 "$log")
 if [[ $i == 1 ]]; then first=$dir; fi
done
cmp "$first/TR-007.pdf" "$dir/TR-007.pdf"
cp "$dir/TR-007.pdf" docs/pdf/
