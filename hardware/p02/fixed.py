"""Generate a conventional fixed-depth control from pinned P01 and the B1 shell."""
import sys
from pathlib import Path
d=Path(sys.argv[1])
p=Path('hardware/p01')
s=(p/'tile.sv').read_text()
s=s[:s.index(' wire next_pending')]+''' assign meta=init || (edit && selected);
 assign pending=run;
 always @(posedge clk) begin
   if(rst || init) begin bias<=0;gate<=default_gate;x<=0;end
   else begin
     if(edit && selected) begin bias<=value; gate<=new_gate; end
     if(rebuild) x<=0;
     else if(move) x<=result;
   end
 end
endmodule
'''
(d/'tile.sv').write_text(s.replace('gate,pending','gate,\n output wire pending').replace('reg gate,','reg gate,').replace('p01_','p02_'))
s=(p/'core.sv').read_text().replace('p01_','p02_')
s=s.replace('if(!(|pending))','if(ticks==N)').replace('send[U] || (rule!=1 && send[W])',"1'b0")
(d/'core.sv').write_text(s)
for f in ('shell.sv','route.tcl','route.sh'):
    (d/f).write_text(Path(__file__).with_name(f).read_text())
