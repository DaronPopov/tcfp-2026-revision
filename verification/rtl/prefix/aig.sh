set -eu
source ../NER-05/env.sh
files=$(awk '/ rtl\// {printf "../NER-04/%s ",$2}' results/closure)
d=$(mktemp -d)
echo "$d"
/usr/bin/time -v timeout 500 yosys -p "read_verilog $files verification/system.v; hierarchy -check -top system06; proc; flatten; opt; memory; opt; async2sync; dffunmap; write_rtlil $d/design.il; techmap; opt_clean; aigmap; opt_clean; check; write_aiger -ascii -symbols $d/full.aag"
