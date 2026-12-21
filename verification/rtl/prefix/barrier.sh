set -eu
source ../NER-05/env.sh
d=$(mktemp -d)
echo "$d"
python3 verification/barrier.py "$d"
cp verification/barrier.sby ../NER-04/rtl/math/q16_16_tanh_lut.v "$d"
cd "$d"
timeout 90 sby barrier.sby
