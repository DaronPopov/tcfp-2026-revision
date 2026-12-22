module two;
reg clk=0,b=0,rx=1; wire tx,led;
always #10 clk=!clk;
h01 dut(clk,b,rx,tx,led);
task verify(input integer expected);
begin
 repeat(273000) @(negedge clk);
 $display("epoch=%h usable=%h armed=%h snapshot=%h",dut.u_cmd.timer.epoch,dut.u_cmd.status_d,dut.u_cmd.timer.armed,dut.u_cmd.timer.snap[1]);
 if(dut.u_cmd.status_d!==32'hd22e2737 || dut.u_cmd.timer.snap[1]!==expected || dut.u_cmd.timer.epoch!==expected || dut.u_cmd.timer.armed!==1 || dut.u_cmd.timer.seq!==0)$fatal;
end endtask
task press;
begin
 b=1; repeat(1000) @(negedge clk); b=0;
end endtask
initial begin
 force dut.locked=0; repeat(12) @(negedge clk); release dut.locked;
 verify(1); press; verify(2); press; verify(3); $finish;
end
endmodule
