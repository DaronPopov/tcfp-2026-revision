set -eu
"$HOME/oss-cad-suite/bin/yosys" -p 'read_verilog -formal -sv hardware/p02/tile.sv hardware/p02/core.sv hardware/p02/shell.sv formal/p02/check.sv; prep -top proof -flatten; chformal -lower; sat -seq 38 -verify -prove-asserts'
