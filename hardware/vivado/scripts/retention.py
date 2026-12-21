"""Prove the extracted candidate tile commit block with arbitrary core responses."""
from pathlib import Path
import os,sys,subprocess
s=Path('rtl/core/tcfp_core_tile.v').read_text().split('// Tile state register')[1]
s=s[s.index('always @'):]
w=Path(sys.argv[1]);w.mkdir()
(w/'commit.sv').write_text('''module commit(input clk,rst,load_en,core_busy,core_done,keep_field,input [127:0] load_state,core_state_out);
reg [127:0] tile_state;
always @(posedge clk) if(!$initstate && !$past(rst) && !rst && $past(core_done && (!load_en || core_busy))) begin
assert(tile_state[31:0]==$past(core_state_out[31:0]));
assert(tile_state[127:64]==$past(core_state_out[127:64]));
assert(tile_state[63:32]==$past(keep_field ? tile_state[63:32] : core_state_out[63:32]));
end
'''+s)
subprocess.run([os.environ['YOSYS'],'-p','read_verilog -formal -sv commit.sv; prep -top commit; async2sync; chformal -lower; opt; sat -seq 3 -prove-asserts -verify'],cwd=w,timeout=120,check=True)
