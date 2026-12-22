module boot;
reg clk=0,b=0,rx=1;wire tx,led;
always #10 clk=!clk;
h01 dut(clk,b,rx,tx,led);
integer n=0;
initial begin
 force dut.locked=0;
 repeat(12) @(negedge clk);
 dut.u_cmd.timer.epoch=32'hffff3ff4;
 dut.u_cmd.timer.exhausted=1;
 release dut.locked;
 while(dut.u_cmd.timer.snap[3]!==8 && n<273000)begin
 @(negedge clk);n++;
 if(tx!==1||dut.tx_start!==0||dut.u_cmd.prog_busy!==0||dut.array_start!==0)$fatal;
 if(n==262146)$display("settle=%h rst=%b",dut.settle,dut.rst);
 end
 $display("elapsed=%d delay=%d status=%h",n,dut.u_cmd.timer.delay_count,dut.u_cmd.status_d);
 if(n!=272186||dut.u_cmd.status_d!==32'hd22e2737||dut.u_cmd.timer.snap[1]!==1)$fatal;
 $finish;
end
endmodule
