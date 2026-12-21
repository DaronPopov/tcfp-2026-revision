source tools/documentation/texenv.sh
if ! test -f "$W/lualatex.fmt";then
(cd "$W"; luahbtex --ini --interaction=nonstopmode --halt-on-error --jobname=lualatex --progname=lualatex lualatex.ini)
fi
d=$(mktemp -d "$W/paper.XXXXXX")
echo "$d"
cp -r docs/publications/. "$d/"
cd "$d"
mkdir texcache
export TEXMFCACHE=texcache
for f in ${PAPERS:-TCFP*.tex}; do
 for i in 1 2;do
  luahbtex --fmt="$W/lualatex.fmt" --progname=lualatex --interaction=nonstopmode --halt-on-error "$f" > "$f.$i.console" || { tail -24 "$f.$i.console";exit 1; }
 done
 grep -E 'Overfull|Missing character|Warning|Output written' "${f%.tex}.log" || true
done
