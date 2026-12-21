from bench import *
import re
w=Path(sys.argv[1]).resolve()
prep(w)
tests=ROOT/'tests'
for src in tests.glob('*.sv'):shutil.copy(src,w)
def mock(src,body):
 return (w/'rtl'/src).read_text().split(');',1)[0]+');\n'+body+'\nendmodule\n'
# Preserve actual interfaces. Only response latency is abstracted.
tile=mock('core/tcfp_core_tile.v',"""
 (* anyseq *) reg [1:0] delay;
 reg [2:0] left;
 always @(posedge clk)begin
  if(rst)left<=0;
  else if(step_start)left<={1'b0,delay}+1;
  else if(left!=0)left<=left-1;
 end
 assign done=left==1;
 assign convergence_flag=0;
 assign state_out=0;
 assign phase_out=0;
 assign busy=left!=0;
""")
mac=mock('core/tcfp_coupling_unit.v',"""
 always @(posedge clk)begin done<=!rst&&start;coupling_accum<=0;end
""")
arr=(w/'rtl/top/tcfp_toroidal_array.v').read_text().split('endmodule')[0]
(w/'abstract.sv').write_text(tile+mac+arr+"""
 integer received;
 always @(posedge clk)begin
  if(rst || fsm_state!=S_RUN)received<=0;
  else received<=received+$countones(pulses);
 end
 always @* if(fsm_state==S_RUN)begin
   assert(received==$countones(completed));
   assert(!(completed & pulses));
   assert(all_done==(received+$countones(pulses)==NUM_CORES));
 end
endmodule
""")
(w/'downstream.sv').write_text(mock('top/tcfp_programmed_top.v',"""
 always @(posedge clk)begin
  done<=!rst && start;busy<=0;convergence_flag<=0;
 end
 assign state_stack_out=0;assign ext_out=0;
"""))
core=(w/'rtl/core/tcfp_iterative_core.v').read_text()
fragment=core[core.index('    wire signed [32:0] converge_delta_ext;'):core.index('`ifdef FORMAL',core.index('    wire signed [32:0] converge_delta_ext;'))]
(w/'numeric.sv').write_text("""module numeric(input signed [31:0] s5_new_value,s5_old_value,epsilon_latched);
"""+fragment+"""
wire signed [33:0] x=s5_new_value,y=s5_old_value;
wire signed [33:0] mag=x>y ? x-y : y-x;
wire signed [31:0] diff;
q16_16_adder #(.SUB(1)) sub(s5_new_value,s5_old_value,diff);
always @* begin
 assert(mag>=0 && converged==(mag<epsilon_latched));
 assert(diff==(x-y>2147483647 ? 34'sd2147483647 : x-y < -34'sd2147483648 ? -34'sd2147483648 : x-y));
end
endmodule
""")
def prove(top,files,depth,extra='',size=0):
 name=top+str(size or '')
 param=f'chparam -set N {size} {top}; ' if size else ''
 seq=f'-seq {depth} -set rst 0 -set-at 1 rst 1 -prove-skip 1' if depth else ''
 cmd=f'read_verilog -formal -sv {files}; {param}prep -top {top} -flatten; memory_map; async2sync; chformal -lower; opt -full; sat {seq} {extra} -prove-asserts -verify -show-ports'
 if len(sys.argv)>2 and name not in sys.argv[2:]:return
 try:
  call([os.getenv('YOSYS','yosys'),'-p',cmd],w,name+'.log',int(os.getenv('SAT_LIMIT','120')))
  assert 'no model found: SUCCESS' in (w/(name+'.log')).read_text()
  print(name,depth,'PASS',flush=True)
 except Exception as e:
  print(name,depth,'INCOMPLETE',type(e).__name__,flush=True);errors.append(name)
errors=[]
prove('barrier','rtl/math/q16_16_tanh_lut.v abstract.sv barrier.sv',25)
prove('numeric','rtl/math/q16_16_adder.v numeric.sv',0)
prove('bounds','rtl/memory/*.v bounds.sv',3,'-set-at 2 alloc 0 -set-at 2 fr 1 -set-at 2 idx 0 -set-at 2 sz 0')
prove('legal','rtl/memory/*.v legal.sv',8)
prove('ownership','rtl/memory/*.v ownership.sv',7,size=4)
prove('ownership','rtl/memory/*.v ownership.sv',5,size=8)
prove('ordering','rtl/memory/*.v rtl/control/*.v rtl/top/tcfp_wave_managed_programmed_top.v downstream.sv order.sv',47)
prove('lane','rtl/math/*.v rtl/core/tcfp_iterative_core.v lane.sv',12,'-set-at 2 start 1')
if errors:sys.exit(1)
