set -euo pipefail
umask 077
export R=$PWD W=${R01_WORK:-$HOME/.cache/tcfp-r01} OLD=${TCFP_HISTORY:-$HOME/tcfp-revision-2026} N=${TCFP_CACHE:-$HOME/.cache/ner06}
export TMPDIR="$W/tmp" XDG_CACHE_HOME="$W/cache" LEAN_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0
export PATH="$N/lean-4.19.0-linux/bin:/usr/bin:$HOME/oss-cad-suite/bin:$PATH"
mkdir -p "$TMPDIR"
