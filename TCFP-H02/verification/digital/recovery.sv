module recovery;
reg clk=0,rst=1,run=0,issue=0,busy=0,fire=0,done=0;
reg [3:0] taps=0;
reg [4:0] index=0;wire [31:0] word;
h02_timer dut(.*);
always #1 clk=!clk;
task tick;begin @(negedge clk);end endtask
initial begin
 // Inject a missed epoch update on only the first fabric edge.
 force dut.epoch=0;tick;release dut.epoch;repeat(10)tick;rst=0;
 repeat(11000)tick;
 for(integer i=0;i<24;i=i+1)begin index=i;tick;$write("%08h",word);end
 $display("");
 if(dut.snap[1]!==0)$fatal;
 rst=1;repeat(100)tick;rst=0;repeat(11000)tick;
 if(dut.snap[1]!==1||dut.snap[3]!==8)$fatal;
 $display("Reset recovered to epoch 1");$finish;
end
endmodule
