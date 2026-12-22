set -euo pipefail
export PAPERS=R02.tex
for i in 1 2; do
 log=$(mktemp)
 bash tools/documentation/papers.sh | tee "$log"
 dir=$(head -1 "$log")
 if [[ $i == 1 ]]; then first=$dir; fi
done
cmp "$first/R02.pdf" "$dir/R02.pdf"
cp "$dir/R02.pdf" docs/pdf/
