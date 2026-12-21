set -eu
root=$PWD
d=$(mktemp -d)
echo "$d"
cp "$2" "$d/stim"
files=$(awk -v r="$root" '/ rtl\// {printf "%s/../NER-04/%s ",r,$2}' results/closure)
cd "$d"
set -- "$1" $files "$root/verification/system.v" "$root/tests/bench.sv"
mode=$1; shift
case "$mode" in
iv) /usr/bin/iverilog -g2012 -s bench -o sim "$@"; /usr/bin/vvp sim >out;;
vl) "$HOME"/oss-cad-suite/bin/verilator --binary -j 3 --timing --top bench -Wno-fatal "$@"; /usr/bin/time -v obj_dir/Vbench >out;;
xs) export PATH=/opt/2025.2/Vivado/bin:$PATH
set -- $(printf "%s\n" "$@" |grep -E "/(tcfp_(cmd_interface|toroidal_array|coupling_unit|core_tile|iterative_core)|q16_16_(adder|multiplier_pipe|multiplier_narrow|divider_pipe|sine_lut|tanh_lut)|system|bench)\.(v|sv)$")
xvlog --relax -sv "$@"; xelab --relax bench -s trial; xsim trial -runall >out;;
esac
