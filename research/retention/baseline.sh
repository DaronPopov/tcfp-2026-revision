set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
d=$(mktemp -d)
echo "Baseline exports $d" >&2
mkdir "$d/r01" "$d/r02"
git archive 77052a3b735d6e2230cb1237698bcab1e388b1b0 | tar -x -C "$d/r01"
git archive a1a579b1706ea24da77a3a01c4d69e9df93b2bc7 | tar -x -C "$d/r02"
(cd "$d/r01" && sha256sum --quiet -c manifests/R01.sha256)
(
 cd "$d/r02"
 sha256sum --quiet -c manifests/R02.sha256
 test "$(wc -l <manifests/R02.sha256)" = 2106
 test "$(readlink TCFP-H05-resume/C/profiles)" = ../../TCFP-H05/C/profiles
 python3 tools/r02/catalog.py
 python3 tools/r02/replay.py > "$d/replay"
 cmp results/r02/replay.txt "$d/replay"
 bash tools/r02/two.sh > "$d/two"
 cmp results/r02/two.txt "$d/two"
 sha256sum --quiet -c manifests/R02.sha256
)
echo "PASS frozen R01 and R02, catalog, measurement audit and reset simulation"
