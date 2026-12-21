set -eu
root=$PWD
d=$(mktemp -d)
echo "$d"
cp fixtures/golden "$d/stim"
awk '/^T /{print $3} /^E /{exit}' results/gold.trace >"$d/reply"
files=$(awk -v r="$root" '/ rtl\// {printf "%s/../NER-04/%s ",r,$2}' results/closure)
export PATH=/opt/2025.2/Vivado/bin:$PATH
cd "$d"
if [ "$1" = rtl ];then
 "$HOME"/oss-cad-suite/bin/verilator --binary -j 3 --timing --top serial06 -Wno-fatal $files "$root/vivado/serial.sv"
 /usr/bin/time -v obj_dir/Vserial06
else
 vivado -mode batch -source "$root/vivado/export.tcl" -tclargs "$2" "$1"
 xvlog device.v /opt/2025.2/Vivado/data/verilog/src/glbl.v
 xvlog -sv "$root/vivado/serial.sv"
 set -- "$1" 
 if [ "$1" = timing ]; then
  xelab serial06 glbl -L simprims_ver -L unisims_ver -L secureip -sdfmax /serial06/dut=slow.sdf -s routed
 else
  xelab serial06 glbl -L unisims_ver -L secureip -s routed
 fi
 /usr/bin/time -v timeout 180 xsim routed -runall
fi
