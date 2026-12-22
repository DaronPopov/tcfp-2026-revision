set -eu
# Assertion-only derived source, never in a build file list.
t=$(mktemp -d)
sed '/^endmodule/i\ always @* if (!rst && run) assert(!(pending \&\& arrive));' hardware/p02/tile.sv >"$t/probe.sv"
grep -q 'assert' "$t/probe.sv"
"$HOME/oss-cad-suite/bin/yosys" -p "read_verilog -formal -sv $t/probe.sv hardware/p02/core.sv hardware/p02/shell.sv formal/p02/check.sv; prep -top proof -flatten; chformal -lower; sat -seq 38 -verify -prove-asserts"
