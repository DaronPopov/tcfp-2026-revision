set -euo pipefail
export PAPERS=TR-008.tex
for i in 1 2; do
 log=$(mktemp)
 bash tools/documentation/papers.sh | tee "$log"
 dir=$(head -1 "$log")
 if [[ $i == 1 ]]; then first=$dir; fi
done
cmp "$first/TR-008.pdf" "$dir/TR-008.pdf"
cp "$dir/TR-008.pdf" docs/pdf/
