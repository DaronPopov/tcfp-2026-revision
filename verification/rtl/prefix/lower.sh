set -eu
source ../NER-05/env.sh
d=$(mktemp -d)
echo "$d"
/usr/bin/time -v timeout 600 yosys -p "read_rtlil $1/design.il; expose w:u_array.pulses w:u_array.completed w:u_array.fsm_state w:u_array.step_start w:u_array.tile_state_out*; techmap; opt_clean; aigmap; setundef -anyseq; write_aiger -ascii -symbols $d/full.aag"
