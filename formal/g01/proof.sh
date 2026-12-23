set -euo pipefail
export PATH=$HOME/.cache/ner06/lean-4.19.0-linux/bin:/usr/bin:$PATH
d=$(realpath "$1")
cd formal/g01
if grep -Ew 'sorry|admit|axiom|native_decide' Geometry.lean Schedule.lean;then exit 1;fi
lean --version
timeout 600 lean -o "$d/Geometry.olean" Geometry.lean >"$d/axioms"
LEAN_PATH="$d" timeout 600 lean Schedule.lean >>"$d/axioms"
cat "$d/axioms"
