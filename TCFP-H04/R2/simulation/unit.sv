module unit;
reg boot=1,clk=0,rst=1,run=0,issue=0,busy=0,fire=0,done=0;
reg [3:0] taps=0;
reg [4:0] index=0;wire [31:0] word;
wire [31:0] status,generation;wire usable; h02_timer dut(.*);
always #1 clk=!clk;
task tick;begin @(negedge clk);end endtask
task launch;begin run=1;tick;tick;tick;issue=1;tick;issue=0;fire=1;tick;fire=0;end endtask
task finishrun;begin done=1;tick;done=0;run=0;tick;end endtask
integer k;
reg [63:0] old;
initial begin
 dut.epoch=32'hffff3ff4;dut.exhausted=1;tick;repeat(3)tick;boot=0;rst=0;
 for(k=0;k<10050;k=k+1)begin if(usable!==(k>=10039)||dut.tick!==k)$fatal;tick;end
 dut.tick=64'hfffffffffffffffa;
 launch;taps=3;tick;taps=12;tick;taps=0;tick;finishrun;
 if(dut.snap[3]!==9||dut.snap[12]!==32'h01020305||{dut.snap[6],dut.snap[7]}-{dut.snap[4],dut.snap[5]}!=5)$fatal;
 old={dut.snap[4],dut.snap[5]};repeat(50)tick;
 if({dut.snap[4],dut.snap[5]}!==old)$fatal;
 launch;taps=15;tick;tick;taps=0;finishrun;if(dut.snap[3]!==10)$fatal;
 launch;taps=7;tick;taps=0;finishrun;if(dut.snap[3]!==10)$fatal;
 launch;repeat(257)tick;taps=15;tick;taps=0;finishrun;if(dut.snap[3]!==10)$fatal;
 run=1;done=1;tick;done=0;run=0;tick;if(dut.snap[3]!==10)$fatal;
 launch;run=0;tick;if(dut.snap[3]!==10)$fatal;
 launch;rst=1;run=0;tick;tick;if(dut.snap[3]!==0||dut.snap[2]!==0)$fatal;rst=0;repeat(10050)tick;
 if(dut.snap[3]!==8||dut.snap[1]!==2||dut.snap[2]!==0)$fatal;
 dut.seq=32'hffffffff; launch;taps=15;tick;taps=0;tick;finishrun;if(dut.snap[3]!==10)$fatal;
 dut.epoch=-1;rst=1;tick;rst=0;repeat(10050)tick;if(usable!==0||!dut.exhausted)$fatal;
 $display("PASS increment wrap skew snapshot duplicate missing overrun stale abort reset");$finish;
end
endmodule
