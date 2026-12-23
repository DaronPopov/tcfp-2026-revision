set -euo pipefail
b=$(realpath "$1")
# Separate TeX caches and paper trees. Read only the pinned distribution and format.
for i in 1 2;do
 w=$b/typeset$i
 mkdir "$w"
 ln -s "$HOME/.cache/tcfp-r01/tex" "$w/tex"
 cp "$HOME/.cache/tcfp-r01/lualatex.fmt" "$w/"
 R01_WORK="$w" PAPERS=TR-019.tex bash tools/documentation/papers.sh >"$w/report"
 cat "$w/report"
 f=$(head -1 "$w/report")/TR-019.pdf
 cp "$f" "$w/"
 pdftotext -layout "$f" "$w/text"
 pdftoppm -scale-to 1100 -png "$f" "$w/page"
 sha256sum "$w/TR-019.pdf"
done
cmp "$b/typeset1/TR-019.pdf" "$b/typeset2/TR-019.pdf"
cmp "$b/typeset1/text" "$b/typeset2/text"
for f in "$b"/typeset1/page-*.png;do cmp "$f" "$b/typeset2/$(basename "$f")";done
