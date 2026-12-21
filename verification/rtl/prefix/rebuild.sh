set -euo pipefail
d=$(mktemp -d "$NER_WORK/rtl.XXXXXXXX")
echo "$d"
(cd ../NER-04; grep ' rtl/' ../NER-06/results/closure |sha256sum -c --quiet)
files=$(awk '/ rtl\// {printf "../NER-04/%s ",$2}' results/closure)
export PATH="$HOME/oss-cad-suite/bin:$PATH"
yosys -V
/usr/bin/time -v yosys -q -p "read_verilog $files verification/system.v; hierarchy -check -top system06; proc; flatten; opt; memory; opt; async2sync; dffunmap; write_rtlil $d/design.il"
/usr/bin/time -v yosys -q -p "read_rtlil $d/design.il; expose w:u_array.pulses w:u_array.completed w:u_array.fsm_state w:u_array.step_start w:u_array.tile_state_out*; techmap; opt_clean; aigmap; setundef -anyseq; write_aiger -ascii -symbols $d/full.aag"
(cd "$d"; sha256sum design.il full.aag > hashes; cat hashes)
