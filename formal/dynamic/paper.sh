set -euo pipefail
export PAPERS=TR-014.tex
for i in 1 2; do
 log=$(mktemp)
 bash tools/documentation/papers.sh | tee "$log"
 dir=$(head -1 "$log")
 if [[ $i == 1 ]]; then first=$dir; fi
done
cmp "$first/TR-014.pdf" "$dir/TR-014.pdf"
cp "$dir/TR-014.pdf" docs/pdf/
