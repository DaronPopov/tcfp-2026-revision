module session;
reg clk=0,b=1,r=1;wire tx,led;always #10 clk=!clk;
h01 dut(clk,b,r,tx,led);
reg [31:0] wordout;integer n=0;
always @(posedge clk)begin
 if(!dut.rst && (dut.array_start || dut.u_cmd.prog_busy))$fatal;
 if(dut.tx_start)begin n=n+1;wordout={wordout[23:0],dut.tx_data};end
end
task ticks(input integer t);repeat(t)@(negedge clk);endtask
task send(input [7:0] a);begin
 r=0;ticks(434);
 for(integer i=0;i<8;i++)begin r=a[i];ticks(434);end
 r=1;ticks(434);end endtask
task check(input [31:0] a); begin
 ticks(18000);$display("reply %h count %d",wordout,n);
 if(n!=4||wordout!==a)$fatal;n=0;end endtask
task boot;begin b=1;r=1;ticks(10);b=0;ticks(150);dut.settle=262144;ticks(5);n=0;end endtask
initial begin
 dut.u_cmd.timer.exhausted=1;dut.u_cmd.timer.epoch=32'hffff3ff4;boot;send('h59);check('h48340500);
 send('h56);check('h48340501);
 send('h4d);ticks(5000);if(n<1)$fatal;boot;
 send('h56);check('h48340500);
 if(dut.u_cmd.timer.epoch!==2)$fatal;
 send('h52);ticks(100);boot;boot;ticks(10060);
 send('h56);check('h48340501);
 if(dut.u_cmd.timer.epoch!==3)$fatal;
 force dut.u_cmd.timer.epoch=0;
 send('h4d);check('h48340500);
 send('h52);send('h1d);check('h04010000);
 $display("PASS first access, pending TX reset, truncated read reset, coalescence, fault visibility");
 $finish;end
endmodule
