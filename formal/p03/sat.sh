set -eu
src="hardware/p03/tile.sv hardware/p03/core.sv hardware/p03/live.sv formal/p03/check.sv"
for def in '' '-D FIX' '-D FIX -D EARLY';do
 "$HOME/oss-cad-suite/bin/yosys" -p "read_verilog -formal -sv $def $src; prep -top proof -flatten; chformal -lower; sat -seq 33 -verify -prove-asserts"
done
