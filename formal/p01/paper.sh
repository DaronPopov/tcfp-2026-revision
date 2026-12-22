set -euo pipefail
export PAPERS=TR-015.tex
for i in 1 2; do
 log=$(mktemp)
 bash tools/documentation/papers.sh | tee "$log"
 dir=$(head -1 "$log")
 if [[ $i == 1 ]]; then first=$dir; fi
done
cmp "$first/TR-015.pdf" "$dir/TR-015.pdf"
cp "$dir/TR-015.pdf" docs/pdf/
