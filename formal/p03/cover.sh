set -eu
src="hardware/p03/tile.sv hardware/p03/core.sv hardware/p03/live.sv formal/p03/check.sv"
# One accepted root then deletion, and a second transaction retaining the same root.
for v in 0 10;do
 "$HOME/oss-cad-suite/bin/yosys" -p "read_verilog -formal -sv $src; prep -top proof -flatten; chformal -lower; sat -seq 33 -set-at 8 samples 10 -set-at 17 samples $v -show t,ready,valid,response,move,pending,exposed,cleared,epoch,take,rst"
done
