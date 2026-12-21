set -euo pipefail
root=$PWD
d=$(mktemp -d "$NER_WORK/implementation.XXXXXXXX")
echo "$d"
cp -r ../NER-04/build/final/{rtl,scripts,tcfp_a200t_top.xdc} "$d/"
cd "$d"
sha256sum --quiet -c "$root/results/closure"
echo "Verified frozen source, constraint and script identities"
unset DISPLAY WAYLAND_DISPLAY
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2
printf '%s\n' 'set_param general.maxThreads 2' 'source scripts/report.tcl' > batch.tcl
/usr/bin/time -v /opt/2025.2/Vivado/bin/vivado -mode batch -source batch.tcl
sha256sum --quiet -c "$root/results/closure"
sha256sum build/*.dcp build/*.rpt > checksums
test -s build/post_route.dcp
mkdir "$root/results/implementation"
cp checksums build/*.rpt "$root/results/implementation/"
echo "Independent batch complete"
