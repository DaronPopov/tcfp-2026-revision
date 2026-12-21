set -eu
d=$(mktemp -d)
echo "$d"
cp -r ../NER-04/build/final/{rtl,scripts,tcfp_a200t_top.xdc} "$d"
(cd "$d"; sha256sum --quiet -c - < "$OLDPWD/results/closure"
 /usr/bin/time -v timeout 7200 /opt/2025.2/Vivado/bin/vivado -mode batch -source scripts/report.tcl)
