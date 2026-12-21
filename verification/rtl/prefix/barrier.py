"""Append observer only to temporary array copy. Cut all response producers."""
from pathlib import Path
import sys
rtl=Path('../NER-04/rtl')
def stub(p,body):
    return (rtl/p).read_text().split(');',1)[0]+');\n'+body+'\nendmodule\n'
tile=stub('core/tcfp_core_tile.v','''
(* anyseq *) wire pulse;
assign done=pulse;
assign busy=0;
assign convergence_flag=0;
assign phase_out=0;
assign state_out=0;''')
mac=stub('core/tcfp_coupling_unit.v','''
(* anyseq *) wire ready;
always @* begin done=ready;coupling_accum=0;end''')
array=(rtl/'top/tcfp_toroidal_array.v').read_text()
assert array.count('endmodule')==1
monitor="""
reg observed=0;
reg [48:0] receipts;
reg expect_check,expect_done,prevreset;
always @(posedge clk)begin
 if(rst)observed<=1;
 prevreset<=rst;
 if(rst || fsm_state!=S_RUN) receipts<=0;
 else receipts<=receipts | pulses;
 expect_check<=!rst && fsm_state==S_RUN && (&(receipts | pulses));
 expect_done<=!rst && fsm_state==S_CHECK && (all_converged || step_count>=max_global_steps);
 if(observed)begin
   assert(completed==receipts);
   assert((fsm_state==S_CHECK)==expect_check);
   assert(array_done==expect_done);
   if(prevreset)assert(fsm_state==S_IDLE && !array_busy && !step_start && !array_done);
   if(fsm_state==S_CHECK) assert(&receipts);
   if(step_start)assert(fsm_state==S_RUN && receipts==0);
   cover(fsm_state==S_RUN && receipts!=0 && !(&receipts) && &(pulses|receipts) && !rst);
   cover(array_done);
 end
end
"""
Path(sys.argv[1],'array.sv').write_text(tile+mac+array.replace('endmodule',monitor+'endmodule'))
