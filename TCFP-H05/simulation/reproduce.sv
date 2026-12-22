module reproduce;
reg clk=0,b=0,rx=1;wire tx,led;
always #10 clk=!clk;
h01 dut(clk,b,rx,tx,led);
task tick;@(negedge clk);endtask
task corrupt;begin
 dut.u_cmd.timer.epoch=32'hffff3ff4;
 dut.u_cmd.timer.exhausted=1;
 dut.u_cmd.timer.armed=0;
end endtask
task status(input [31:0] e);begin
 wait(!dut.rst);repeat(10060)tick;
 $display("status=%h epoch=%h",dut.u_cmd.status_d,dut.u_cmd.generation_d);
`ifdef R2
 if(dut.u_cmd.status_d!==32'hd22e2737||dut.u_cmd.generation_d!==e)$fatal;
`else
 if(dut.u_cmd.status_d!==32'hd11a2737||dut.u_cmd.generation_d!==32'hffff3ff4)$fatal;
`endif
end endtask
initial begin
 force dut.locked=0;repeat(20)tick;
 corrupt;release dut.locked;
 repeat(64)tick;corrupt;
 status(1);
 b=1;repeat(12)tick;b=0;
 status(2);
 $finish;end
initial begin repeat(560000)tick;$fatal;end
endmodule
