set -eu
source ../NER-05/env.sh
yosys -q -p "read_verilog ../NER-04/rtl/math/q16_16_adder.v; hierarchy -top q16_16_adder; proc; flatten; opt; memory; opt; async2sync; dffunmap; techmap; opt_clean; aigmap; setundef -anyseq; write_aiger -ascii -symbols verification/add.aag"
