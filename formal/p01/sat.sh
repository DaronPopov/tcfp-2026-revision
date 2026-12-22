set -eu
"$HOME/oss-cad-suite/bin/yosys" -p 'read_verilog -formal -sv hardware/p01/tile.sv hardware/p01/core.sv formal/p01/check.sv; prep -top proof -flatten; chformal -lower; sat -seq 18 -verify -prove-asserts'
