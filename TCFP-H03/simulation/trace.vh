 integer csv;
 initial begin
  csv=$fopen("pipeline.csv","w");
  $fdisplay(csv,"id,t,runner,array,I,couple,mul_step,add_valid,couple_done,S,busy0,stage0,busy1,stage1,mask,completed,D,opcode,iterations");
 end
 `define C0 dut.u_array.gen_row[0].gen_col[0]
 `define C1 dut.u_array.gen_row[0].gen_col[1]
 always @(posedge clk) if(!dut.rst && (dut.u_cmd.prog_busy||dut.u_cmd.timer.prev))
 $fdisplay(csv,"%0d,%0d,%0d,%0d,%b,%b,%0d,%b,%b,%b,%b,%0d,%b,%0d,%h,%h,%b,%0d,%0d",id,edgecount,dut.u_cmd.prog_state,dut.u_array.fsm_state,dut.array_start,dut.u_array.couple_start,`C0.u_coupling.mul_step,`C0.u_coupling.add_valid,`C0.u_coupling.done,dut.u_array.step_start,`C0.u_tile.u_core.busy,`C0.u_tile.u_core.pipe_stage,`C1.u_tile.u_core.busy,`C1.u_tile.u_core.pipe_stage,dut.u_array.pulses,dut.u_array.completed,dut.array_done,dut.opcode,dut.iterations);
