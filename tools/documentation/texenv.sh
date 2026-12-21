source tools/reproduce/env.sh
export TEXMFHOME="$W/tex/usr/share/texlive/texmf-dist" TEXMFVAR="$W/texvar" TEXMFCONFIG="$W/texcfg" TEXMFCACHE="$W/texcache"
export SOURCE_DATE_EPOCH=1797811200 FORCE_SOURCE_DATE=1 TZ=UTC
mkdir -p "$TEXMFVAR" "$TEXMFCONFIG" "$TEXMFCACHE"
